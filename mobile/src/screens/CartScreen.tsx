import { useEffect } from "react";
import { ScrollView, StyleSheet, Text, TouchableOpacity, View } from "react-native";
import type { NativeStackScreenProps } from "@react-navigation/native-stack";
import type { RootStackParamList } from "../../App";
import { useAuth } from "../context/AuthContext";
import { useCart } from "../context/CartContext";
import { formatBRL, theme } from "../theme";

type Props = NativeStackScreenProps<RootStackParamList, "Cart">;

export default function CartScreen({ navigation }: Props) {
  const { user } = useAuth();
  const { cart, refresh, remove } = useCart();

  useEffect(() => {
    refresh();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  if (!user) {
    return (
      <View style={styles.center}>
        <Text style={styles.muted}>Entre para ver seu carrinho.</Text>
        <TouchableOpacity style={styles.button} onPress={() => navigation.navigate("Login")}>
          <Text style={styles.buttonText}>Entrar</Text>
        </TouchableOpacity>
      </View>
    );
  }

  if (!cart || cart.itens.length === 0) {
    return (
      <View style={styles.center}>
        <Text style={styles.muted}>Seu carrinho está vazio.</Text>
      </View>
    );
  }

  return (
    <View style={styles.container}>
      <ScrollView contentContainerStyle={styles.list}>
        {cart.itens.map((item) => (
          <View key={item.variante_id} style={styles.item}>
            <View style={{ flex: 1 }}>
              <Text style={styles.itemName}>{item.produto_nome}</Text>
              <Text style={styles.itemVariant}>
                {item.variante_label} · {item.quantidade}x
              </Text>
            </View>
            <Text style={styles.itemPrice}>{formatBRL(item.subtotal_centavos)}</Text>
            <TouchableOpacity onPress={() => remove(item.variante_id)}>
              <Text style={styles.remove}>✕</Text>
            </TouchableOpacity>
          </View>
        ))}
      </ScrollView>

      <View style={styles.summary}>
        <View style={styles.row}>
          <Text style={styles.muted}>Subtotal</Text>
          <Text style={styles.value}>{formatBRL(cart.subtotal_centavos)}</Text>
        </View>
        <View style={styles.row}>
          <Text style={styles.muted}>Frete</Text>
          <Text style={styles.value}>
            {cart.frete_centavos === 0 ? "Grátis" : formatBRL(cart.frete_centavos)}
          </Text>
        </View>
        <View style={styles.row}>
          <Text style={styles.total}>Total</Text>
          <Text style={styles.total}>{formatBRL(cart.total_centavos)}</Text>
        </View>
        <TouchableOpacity
          style={[styles.button, cart.tem_indisponivel && styles.disabled]}
          disabled={cart.tem_indisponivel}
          onPress={() => navigation.navigate("Checkout")}
        >
          <Text style={styles.buttonText}>Finalizar compra</Text>
        </TouchableOpacity>
      </View>
    </View>
  );
}

const styles = StyleSheet.create({
  center: { flex: 1, justifyContent: "center", alignItems: "center", backgroundColor: theme.bg, padding: 24 },
  container: { flex: 1, backgroundColor: theme.bg },
  list: { padding: 16 },
  item: {
    flexDirection: "row",
    alignItems: "center",
    gap: 12,
    paddingVertical: 12,
    borderBottomWidth: 1,
    borderBottomColor: theme.border,
  },
  itemName: { color: theme.text, fontWeight: "500" },
  itemVariant: { color: theme.textMuted, fontSize: 12, marginTop: 2 },
  itemPrice: { color: theme.text, fontWeight: "600" },
  remove: { color: theme.textMuted, fontSize: 16, paddingHorizontal: 4 },
  summary: {
    borderTopWidth: 1,
    borderTopColor: theme.border,
    padding: 16,
    backgroundColor: theme.surface,
  },
  row: { flexDirection: "row", justifyContent: "space-between", paddingVertical: 4 },
  muted: { color: theme.textMuted },
  value: { color: theme.text },
  total: { color: theme.primary, fontWeight: "700", fontSize: 18 },
  button: {
    backgroundColor: theme.primary,
    borderRadius: theme.radius,
    padding: 14,
    alignItems: "center",
    marginTop: 12,
  },
  disabled: { opacity: 0.5 },
  buttonText: { color: theme.onPrimary, fontWeight: "700", fontSize: 16 },
});
