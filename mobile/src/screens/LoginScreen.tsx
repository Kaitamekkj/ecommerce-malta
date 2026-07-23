import { useState } from "react";
import { StyleSheet, Text, TextInput, TouchableOpacity, View } from "react-native";
import type { NativeStackScreenProps } from "@react-navigation/native-stack";
import type { RootStackParamList } from "../../App";
import { useAuth } from "../context/AuthContext";
import { useCart } from "../context/CartContext";
import { theme } from "../theme";

type Props = NativeStackScreenProps<RootStackParamList, "Login">;

export default function LoginScreen({ navigation }: Props) {
  const { login } = useAuth();
  const { refresh } = useCart();
  const [email, setEmail] = useState("");
  const [senha, setSenha] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  const onSubmit = async () => {
    setError(null);
    setBusy(true);
    try {
      await login(email.trim(), senha);
      await refresh();
      navigation.goBack();
    } catch (e: any) {
      setError(e?.message ?? "Erro ao entrar");
    } finally {
      setBusy(false);
    }
  };

  return (
    <View style={styles.container}>
      <Text style={styles.brand}>Malta</Text>
      <Text style={styles.tagline}>E-COMMERCE OMNICHANNEL</Text>

      {error && <Text style={styles.error}>{error}</Text>}
      <Text style={styles.label}>E-mail</Text>
      <TextInput
        style={styles.input}
        value={email}
        onChangeText={setEmail}
        autoCapitalize="none"
        keyboardType="email-address"
        placeholderTextColor={theme.textMuted}
      />
      <Text style={styles.label}>Senha</Text>
      <TextInput
        style={styles.input}
        value={senha}
        onChangeText={setSenha}
        secureTextEntry
        placeholderTextColor={theme.textMuted}
      />
      <TouchableOpacity style={[styles.button, busy && styles.disabled]} disabled={busy} onPress={onSubmit}>
        <Text style={styles.buttonText}>{busy ? "Entrando..." : "Entrar"}</Text>
      </TouchableOpacity>
    </View>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1, padding: 24, justifyContent: "center", backgroundColor: theme.bg },
  brand: { color: theme.neon, fontSize: 40, fontWeight: "700", textAlign: "center" },
  tagline: {
    color: theme.textMuted,
    textAlign: "center",
    letterSpacing: 3,
    fontSize: 11,
    marginBottom: 32,
  },
  label: { color: theme.textMuted, fontSize: 13, marginBottom: 6, marginTop: 12 },
  input: {
    backgroundColor: theme.surface2,
    borderWidth: 1,
    borderColor: theme.border,
    borderRadius: theme.radius,
    padding: 12,
    color: theme.text,
  },
  button: {
    backgroundColor: theme.primary,
    borderRadius: theme.radius,
    padding: 14,
    alignItems: "center",
    marginTop: 24,
  },
  disabled: { opacity: 0.5 },
  buttonText: { color: theme.onPrimary, fontWeight: "700", fontSize: 16 },
  error: {
    color: theme.error,
    backgroundColor: "rgba(228,114,111,0.12)",
    padding: 10,
    borderRadius: theme.radius,
    textAlign: "center",
  },
});
