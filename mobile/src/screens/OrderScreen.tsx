import { useEffect, useState } from "react";
import {
  ActivityIndicator,
  ScrollView,
  StyleSheet,
  Text,
  TouchableOpacity,
  View,
} from "react-native";
import type { NativeStackScreenProps } from "@react-navigation/native-stack";
import type { RootStackParamList } from "../../App";
import { Order, orderApi, STATUS_LABEL } from "../api";
import { formatBRL, theme } from "../theme";

type Props = NativeStackScreenProps<RootStackParamList, "Order">;

export default function OrderScreen({ route, navigation }: Props) {
  const { id } = route.params;
  const [order, setOrder] = useState<Order | null>(null);
  const [busy, setBusy] = useState(false);

  const load = () => orderApi.get(id).then(setOrder).catch(() => undefined);

  useEffect(() => {
    load();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [id]);

  const simular = async (aprovar: boolean) => {
    setBusy(true);
    try {
      setOrder(await orderApi.simular(id, aprovar));
    } finally {
      setBusy(false);
    }
  };

  if (!order) {
    return (
      <View style={styles.center}>
        <ActivityIndicator color={theme.primary} />
      </View>
    );
  }

  const pendente = order.status === "aguardando_pagamento";
  const pago = order.status === "pago";

  return (
    <ScrollView contentContainerStyle={styles.container}>
      <Text style={styles.title}>Pedido #{order.id}</Text>
      <Text style={styles.status}>{STATUS_LABEL[order.status] ?? order.status}</Text>

      {pago && <Text style={styles.success}>Pagamento confirmado! Pedido em preparação.</Text>}

      {pendente && order.pagamento && (
        <View style={styles.panel}>
          {order.pagamento.pix_copia_cola && (
            <>
              <Text style={styles.panelTitle}>Pague com PIX</Text>
              <Text style={styles.code}>{order.pagamento.pix_copia_cola}</Text>
            </>
          )}
          {order.pagamento.boleto_linha_digitavel && (
            <>
              <Text style={styles.panelTitle}>Boleto</Text>
              <Text style={styles.code}>{order.pagamento.boleto_linha_digitavel}</Text>
            </>
          )}
          <Text style={styles.muted}>Ambiente de teste — simule o retorno do banco:</Text>
          <TouchableOpacity style={[styles.button, busy && styles.disabled]} disabled={busy} onPress={() => simular(true)}>
            <Text style={styles.buttonText}>Simular pagamento aprovado</Text>
          </TouchableOpacity>
          <TouchableOpacity style={styles.secondary} disabled={busy} onPress={() => simular(false)}>
            <Text style={styles.secondaryText}>Simular recusa</Text>
          </TouchableOpacity>
        </View>
      )}

      <View style={styles.totalRow}>
        <Text style={styles.total}>Total</Text>
        <Text style={styles.total}>{formatBRL(order.total_centavos)}</Text>
      </View>

      <TouchableOpacity style={styles.secondary} onPress={() => navigation.navigate("Catalog")}>
        <Text style={styles.secondaryText}>Voltar à loja</Text>
      </TouchableOpacity>
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  center: { flex: 1, justifyContent: "center", alignItems: "center", backgroundColor: theme.bg },
  container: { padding: 16 },
  title: { color: theme.text, fontSize: 24, fontWeight: "700" },
  status: { color: theme.primary, fontSize: 16, marginTop: 4, marginBottom: 16 },
  success: {
    color: theme.success,
    backgroundColor: "rgba(111,206,143,0.12)",
    padding: 12,
    borderRadius: theme.radius,
    marginBottom: 16,
  },
  panel: {
    backgroundColor: theme.surface,
    borderWidth: 1,
    borderColor: theme.primary,
    borderRadius: theme.radius,
    padding: 16,
    marginBottom: 16,
  },
  panelTitle: { color: theme.primary, fontWeight: "600", marginBottom: 8 },
  code: {
    color: theme.textMuted,
    backgroundColor: theme.surface2,
    padding: 10,
    borderRadius: 8,
    fontSize: 12,
    marginBottom: 12,
  },
  muted: { color: theme.textMuted, marginBottom: 8, fontSize: 12 },
  button: {
    backgroundColor: theme.primary,
    borderRadius: theme.radius,
    padding: 14,
    alignItems: "center",
  },
  disabled: { opacity: 0.5 },
  buttonText: { color: theme.onPrimary, fontWeight: "700" },
  secondary: {
    borderWidth: 1,
    borderColor: theme.border,
    borderRadius: theme.radius,
    padding: 12,
    alignItems: "center",
    marginTop: 10,
  },
  secondaryText: { color: theme.textMuted },
  totalRow: { flexDirection: "row", justifyContent: "space-between", marginTop: 8 },
  total: { color: theme.primary, fontWeight: "700", fontSize: 18 },
});
