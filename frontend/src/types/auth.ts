export type UserTipo = "admin" | "cliente" | "funcionario";

export interface User {
  id: number;
  nome: string;
  email: string;
  telefone: string | null;
  tipo: UserTipo;
  ativo: boolean;
  created_at: string;
}

export interface TokenResponse {
  access_token: string;
  refresh_token: string;
  token_type: string;
  user: User;
}

export interface RegisterData {
  nome: string;
  email: string;
  senha: string;
  telefone?: string;
}
