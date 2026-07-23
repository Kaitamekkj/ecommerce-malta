import type { ProductListItem } from "./catalog";

export interface Address {
  id: number;
  apelido: string;
  cep: string;
  logradouro: string;
  numero: string;
  complemento: string | null;
  bairro: string;
  cidade: string;
  uf: string;
  padrao: boolean;
}

export type AddressInput = Omit<Address, "id">;

export interface FavoriteItem {
  produto: ProductListItem;
  created_at: string;
}

export interface CashbackEntry {
  id: number;
  valor_centavos: number;
  descricao: string;
  created_at: string;
}

export interface CashbackSummary {
  saldo_centavos: number;
  lancamentos: CashbackEntry[];
}
