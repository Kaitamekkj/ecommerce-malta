export interface Category {
  id: number;
  nome: string;
  slug: string;
}

export interface Brand {
  id: number;
  nome: string;
  slug: string;
}

export interface Variant {
  id: number;
  sku: string;
  codigo_barras: string | null;
  atributos: Record<string, string>;
  preco_centavos: number;
  preco_promocional_centavos: number | null;
  preco_vigente_centavos: number;
  em_promocao: boolean;
  ativo: boolean;
}

export interface ProductImage {
  id: number;
  url: string;
  alt: string | null;
  ordem: number;
}

export interface Product {
  id: number;
  nome: string;
  slug: string;
  descricao: string | null;
  tipo_produto: string;
  categoria: Category;
  marca: Brand | null;
  variantes: Variant[];
  imagens: ProductImage[];
}

export interface ProductListItem {
  id: number;
  nome: string;
  slug: string;
  categoria: Category;
  marca: Brand | null;
  imagem: string | null;
  preco_centavos: number | null;
  preco_vigente_centavos: number | null;
  em_promocao: boolean;
}

export interface ProductListResponse {
  items: ProductListItem[];
  total: number;
  page: number;
  page_size: number;
}
