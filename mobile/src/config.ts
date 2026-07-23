import { Platform } from "react-native";

// Base da API.
// - Web (expo web): localhost funciona.
// - Emulador Android: use http://10.0.2.2:8001
// - Celular físico (Expo Go): troque para o IP da sua máquina na LAN,
//   ex.: http://192.168.0.10:8001
export const API_BASE =
  Platform.OS === "web" ? "http://localhost:8001" : "http://10.0.2.2:8001";
