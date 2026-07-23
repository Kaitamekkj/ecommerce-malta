// Identidade visual Malta — espelha frontend/src/styles/tokens.css
export const theme = {
  bg: "#0b0b0f",
  surface: "#15151b",
  surface2: "#1e1e26",
  border: "#2b2b35",
  primary: "#d9a93f",
  primaryHover: "#e9bc55",
  onPrimary: "#17120a",
  neon: "#f7e27e",
  text: "#f2efe6",
  textMuted: "#a49e8f",
  success: "#6fce8f",
  warning: "#e9c35b",
  error: "#e4726f",
  radius: 12,
};

export function formatBRL(centavos: number): string {
  return "R$ " + (centavos / 100).toFixed(2).replace(".", ",");
}
