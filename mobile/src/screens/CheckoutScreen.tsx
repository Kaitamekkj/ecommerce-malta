import { useEffect, useState } from "react";
import {
  ActivityIndicator,
  Pressable,
  ScrollView,
  StyleSheet,
  Text,
  TouchableOpacity,
  View,
} from "react-native";
import type { NativeStackScreenProps } from "@react-navigation/native-stack";
import type { RootStackParamList } from "../../App";
import { Address, orderApi } from "../api";
import { useCart } from "../context/CartContext";
import { formatBRL, theme } from "../theme";

type Props = NativeStackScreenProps<RootStackParamList, "Checkout">;

const METODOS = [
  { id: "pix", label: "PIX" },
  { id: "boleto", label: "Boleto" },
];

export default function CheckoutScreen({ navigation }: Props) {
  const { cart, refresh } = useCart();
  const [enderecos, setEnderecos] = useState<Address[] | null>(null);
  const [enderecoId, setEnderecoId] = useState<number | null>(null);
  const [metodo, setMetodo] = useState("pix");
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    orderApi.enderecos().then((list) => {
      setEnderecos(list);
      setEnderecoId(list.find((e) => e.padrao)?.id ?? list[0]?.id ?? null);
    });
  }, []);

  const confirmar = async () => {
    if (!enderecoId) {
      setError("Cadastre um endereço na versão web antes de finalizar.");
      return;
    }
    setBusy(true);
    setError(null);
    try {
      const order = await orderApi.checkout(enderecoId, metodo);
      await refresh();
      navigation.replace("Order", { id: order.id });
    } catch (e: any) {
      setError(e?.message ?? "Erro ao finalizar");
    } finally {
      setBusy(false);
    }
  };

  if (!enderecos || !cart) {
    return (
      <View style={styles.center}>
        <ActivityIndicator color={theme.primary} />
      </View>
    );
  }

  return (
    <ScrollView contentContainerStyle={styles.container}>
      {error && <Text style={styles.error}>{error}</Text>}

      <Text style={styles.section}>Endereço de entrega</Text>
      {enderecos.length === 0 ? (
        <Text style={styles.muted}>Nenhum endereço cadastrado.</Text>
      ) : (
        enderecos.map((e) => (
          <Pressable
            key={e.id}
            style={[styles.option, enderecoId === e.id && styles.optionSelected]}
            onPress={() => setEnderecoId(e.id)}
          >
            <Text style={styles.optionText}>
              {e.apelido} — {e.logradouro}, {e.numero}, {e.cidade}/{e.uf}
            </Text>
          </Pressable>
        ))
      )}

      <Text style={styles.section}>Forma de pagamento</Text>
      {METODOS.map((m) => (
        <Pressable
          key={m.id}
          style={[styles.option, metodo === m.id && styles.optionSelected]}
          onPress={() => setMetodo(m.id)}
        >
          <Text style={styles.optionText}>{m.label}</Text>
        </Pressable>
      ))}

      <View style={styles.totalRow}>
        <Text style={styles.total}>Total</Text>
        <Text style={styles.total}>{formatBRL(cart.total_centavos)}</Text>
      </View>

      <TouchableOpacity style={[styles.button, busy && styles.disabled]} disabled={busy} onPress={confirmar}>
        <Text style={styles.buttonText}>{busy ? "Processando..." : "Confirmar pedido"}</Text>
      </TouchableOpacity>
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  center: { flex: 1, justifyContent: "center", alignItems: "center", backgroundColor: theme.bg },
  container: { padding: 16 },
  section: { color: theme.primary, fontWeight: "600", marginTop: 20, marginBottom: 10, fontSize: 15 },
  option: {
    borderWidth: 1,
    borderColor: theme.border,
    borderRadius: theme.radius,
    padding: 14,
    marginBottom: 8,
  },
  optionSelected: { borderColor: theme.primary, backgroundColor: "rgba(217,169,63,0.08)" },
  optionText: { color: theme.text },
  muted: { color: theme.textMuted },
  totalRow: { flexDirection: "row", justifyContent: "space-between", marginTop: 24 },
  total: { color: theme.primary, fontWeight: "700", fontSize: 18 },
  button: {
    backgroundColor: theme.primary,
    borderRadius: theme.radius,
    padding: 14,
    alignItems: "center",
    marginTop: 20,
  },
  disabled: { opacity: 0.5 },
  buttonText: { color: theme.onPrimary, fontWeight: "700", fontSize: 16 },
  error: {
    color: theme.error,
    backgroundColor: "rgba(228,114,111,0.12)",
    padding: 10,
    borderRadius: theme.radius,
    marginBottom: 12,
  },
});
