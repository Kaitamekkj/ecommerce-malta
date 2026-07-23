import { useEffect, useState } from "react";
import {
  ActivityIndicator,
  FlatList,
  Image,
  Pressable,
  StyleSheet,
  Text,
  TouchableOpacity,
  View,
} from "react-native";
import type { NativeStackScreenProps } from "@react-navigation/native-stack";
import type { RootStackParamList } from "../../App";
import { catalogApi, ProductListItem } from "../api";
import { useCart } from "../context/CartContext";
import { formatBRL, theme } from "../theme";

type Props = NativeStackScreenProps<RootStackParamList, "Catalog">;

export default function CatalogScreen({ navigation }: Props) {
  const { totalItens } = useCart();
  const [produtos, setProdutos] = useState<ProductListItem[] | null>(null);

  useEffect(() => {
    catalogApi
      .produtos()
      .then((r) => setProdutos(r.items))
      .catch(() => setProdutos([]));
  }, []);

  useEffect(() => {
    navigation.setOptions({
      headerRight: () => (
        <TouchableOpacity onPress={() => navigation.navigate("Cart")}>
          <Text style={styles.cartBtn}>Carrinho{totalItens > 0 ? ` (${totalItens})` : ""}</Text>
        </TouchableOpacity>
      ),
    });
  }, [navigation, totalItens]);

  if (!produtos) {
    return (
      <View style={styles.center}>
        <ActivityIndicator color={theme.primary} />
      </View>
    );
  }

  return (
    <FlatList
      data={produtos}
      keyExtractor={(p) => String(p.id)}
      contentContainerStyle={styles.list}
      numColumns={2}
      columnWrapperStyle={styles.row}
      renderItem={({ item }) => (
        <Pressable style={styles.card} onPress={() => navigation.navigate("Product", { slug: item.slug })}>
          <View style={styles.imageBox}>
            {item.imagem ? (
              <Image source={{ uri: item.imagem }} style={styles.image} />
            ) : (
              <Text style={styles.placeholder}>Malta</Text>
            )}
            {item.em_promocao && (
              <View style={styles.promoBadge}>
                <Text style={styles.promoText}>Promoção</Text>
              </View>
            )}
          </View>
          {item.marca && <Text style={styles.brand}>{item.marca.nome.toUpperCase()}</Text>}
          <Text style={styles.name} numberOfLines={2}>
            {item.nome}
          </Text>
          {item.preco_vigente_centavos != null && (
            <Text style={styles.price}>{formatBRL(item.preco_vigente_centavos)}</Text>
          )}
        </Pressable>
      )}
    />
  );
}

const styles = StyleSheet.create({
  center: { flex: 1, justifyContent: "center", alignItems: "center", backgroundColor: theme.bg },
  list: { padding: 12 },
  row: { gap: 12 },
  card: {
    flex: 1,
    backgroundColor: theme.surface,
    borderRadius: theme.radius,
    borderWidth: 1,
    borderColor: theme.border,
    marginBottom: 12,
    overflow: "hidden",
    padding: 10,
  },
  imageBox: {
    aspectRatio: 1,
    backgroundColor: theme.surface2,
    borderRadius: 8,
    alignItems: "center",
    justifyContent: "center",
    marginBottom: 8,
    overflow: "hidden",
  },
  image: { width: "100%", height: "100%" },
  placeholder: { color: theme.border, fontSize: 24 },
  promoBadge: {
    position: "absolute",
    top: 6,
    left: 6,
    backgroundColor: theme.primary,
    borderRadius: 20,
    paddingHorizontal: 8,
    paddingVertical: 2,
  },
  promoText: { color: theme.onPrimary, fontSize: 10, fontWeight: "700" },
  brand: { color: theme.primary, fontSize: 10, letterSpacing: 1 },
  name: { color: theme.text, fontSize: 14, marginVertical: 4 },
  price: { color: theme.text, fontWeight: "700" },
  cartBtn: { color: theme.primary, fontWeight: "600" },
});
