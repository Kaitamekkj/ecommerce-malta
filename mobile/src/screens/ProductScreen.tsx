import { useEffect, useState } from "react";
import {
  ActivityIndicator,
  Image,
  Pressable,
  ScrollView,
  StyleSheet,
  Text,
  TouchableOpacity,
  View,
} from "react-native";
import type { NativeStackScreenProps } from "@react-navigation/native-stack";
import type { RootStackParamList } from "../../App";
import { catalogApi, Product, Variant } from "../api";
import { useAuth } from "../context/AuthContext";
import { useCart } from "../context/CartContext";
import { formatBRL, theme } from "../theme";

type Props = NativeStackScreenProps<RootStackParamList, "Product">;

function label(v: Variant): string {
  const vals = Object.values(v.atributos);
  return vals.length ? vals.join(" / ") : v.sku;
}

export default function ProductScreen({ route, navigation }: Props) {
  const { slug } = route.params;
  const { user } = useAuth();
  const { add } = useCart();
  const [product, setProduct] = useState<Product | null>(null);
  const [selected, setSelected] = useState<Variant | null>(null);
  const [disponivel, setDisponivel] = useState<number | null>(null);
  const [msg, setMsg] = useState<string | null>(null);
  const [adding, setAdding] = useState(false);

  useEffect(() => {
    catalogApi.produto(slug).then((p) => {
      setProduct(p);
      setSelected(p.variantes.find((v) => v.ativo) ?? null);
    });
  }, [slug]);

  useEffect(() => {
    if (!selected) return;
    setDisponivel(null);
    catalogApi
      .disponibilidade(selected.id)
      .then((d) => setDisponivel(d.disponivel))
      .catch(() => setDisponivel(null));
  }, [selected]);

  const onAdd = async () => {
    if (!user) {
      navigation.navigate("Login");
      return;
    }
    if (!selected) return;
    setAdding(true);
    setMsg(null);
    try {
      await add(selected.id);
      setMsg("Adicionado ao carrinho!");
    } catch (e: any) {
      setMsg(e?.message ?? "Erro ao adicionar");
    } finally {
      setAdding(false);
    }
  };

  if (!product) {
    return (
      <View style={styles.center}>
        <ActivityIndicator color={theme.primary} />
      </View>
    );
  }

  const esgotado = disponivel === 0;

  return (
    <ScrollView contentContainerStyle={styles.container}>
      <View style={styles.imageBox}>
        {product.imagens[0] ? (
          <Image source={{ uri: product.imagens[0].url }} style={styles.image} />
        ) : (
          <Text style={styles.placeholder}>Malta</Text>
        )}
      </View>
      <Text style={styles.name}>{product.nome}</Text>
      {product.descricao && <Text style={styles.desc}>{product.descricao}</Text>}

      {product.variantes.filter((v) => v.ativo).length > 1 && (
        <View style={styles.variants}>
          {product.variantes
            .filter((v) => v.ativo)
            .map((v) => (
              <Pressable
                key={v.id}
                style={[styles.chip, selected?.id === v.id && styles.chipActive]}
                onPress={() => setSelected(v)}
              >
                <Text style={[styles.chipText, selected?.id === v.id && styles.chipTextActive]}>
                  {label(v)}
                </Text>
              </Pressable>
            ))}
        </View>
      )}

      {selected && <Text style={styles.price}>{formatBRL(selected.preco_vigente_centavos)}</Text>}
      {disponivel != null && (
        <Text style={[styles.stock, esgotado ? styles.stockOut : styles.stockOk]}>
          {esgotado ? "Esgotado" : disponivel <= 5 ? `Últimas ${disponivel} unidades` : "Em estoque"}
        </Text>
      )}

      <TouchableOpacity
        style={[styles.button, (esgotado || adding) && styles.buttonDisabled]}
        disabled={esgotado || adding}
        onPress={onAdd}
      >
        <Text style={styles.buttonText}>
          {esgotado ? "Esgotado" : adding ? "Adicionando..." : "Adicionar ao carrinho"}
        </Text>
      </TouchableOpacity>
      {msg && <Text style={styles.msg}>{msg}</Text>}
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  center: { flex: 1, justifyContent: "center", alignItems: "center", backgroundColor: theme.bg },
  container: { padding: 16 },
  imageBox: {
    aspectRatio: 1,
    backgroundColor: theme.surface2,
    borderRadius: theme.radius,
    alignItems: "center",
    justifyContent: "center",
    overflow: "hidden",
    marginBottom: 16,
  },
  image: { width: "100%", height: "100%" },
  placeholder: { color: theme.border, fontSize: 32 },
  name: { color: theme.text, fontSize: 22, fontWeight: "700", marginBottom: 8 },
  desc: { color: theme.textMuted, lineHeight: 22, marginBottom: 16 },
  variants: { flexDirection: "row", flexWrap: "wrap", gap: 8, marginBottom: 16 },
  chip: {
    borderWidth: 1,
    borderColor: theme.border,
    borderRadius: 20,
    paddingHorizontal: 14,
    paddingVertical: 6,
    backgroundColor: theme.surface,
  },
  chipActive: { backgroundColor: theme.primary, borderColor: theme.primary },
  chipText: { color: theme.textMuted },
  chipTextActive: { color: theme.onPrimary, fontWeight: "600" },
  price: { color: theme.primary, fontSize: 26, fontWeight: "700", marginBottom: 8 },
  stock: { fontSize: 13, marginBottom: 16 },
  stockOk: { color: theme.success },
  stockOut: { color: theme.error },
  button: {
    backgroundColor: theme.primary,
    borderRadius: theme.radius,
    padding: 14,
    alignItems: "center",
  },
  buttonDisabled: { opacity: 0.5 },
  buttonText: { color: theme.onPrimary, fontWeight: "700", fontSize: 16 },
  msg: { color: theme.success, textAlign: "center", marginTop: 12 },
});
