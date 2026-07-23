# Malta — App Mobile (FASE 12)

App React Native (Expo + TypeScript) que consome **o mesmo backend** da loja web.
Cobre os fluxos essenciais: login → navegar → produto → carrinho → checkout → status do pedido.

## Pré-requisitos

- Node 18+
- Backend rodando (`docker compose up` na raiz do projeto → API em `http://localhost:8001`)
- Para celular físico: [Expo Go](https://expo.dev/go) instalado

## Rodando

```bash
cd mobile
npm install
npm start
```

Depois escolha a plataforma:

| Alvo | Comando | Base da API usada |
|------|---------|-------------------|
| Web (navegador) | `npm run web` | `http://localhost:8001` |
| Emulador Android | `npm run android` | `http://10.0.2.2:8001` |
| iOS (simulador) | `npm run ios` | ajustar em `src/config.ts` |
| Celular físico (Expo Go) | `npm start` + escanear QR | **ajustar** para o IP da máquina na LAN |

### Celular físico

Edite `src/config.ts` e troque a base para o IP da sua máquina na rede local
(ex.: `http://192.168.0.10:8001`) — `localhost`/`10.0.2.2` não alcançam o backend
a partir do aparelho. Garanta que o Docker expõe a porta 8001 na LAN.

## Estrutura

```
mobile/
├── App.tsx                 # navegação (React Navigation) + providers
├── src/
│   ├── config.ts           # base da API por plataforma
│   ├── theme.ts            # identidade Malta (mesmas cores do web)
│   ├── api.ts              # cliente com auto-refresh + endpoints
│   ├── context/            # AuthContext, CartContext
│   └── screens/            # Catalog, Product, Cart, Checkout, Order, Login
```

## Notas

- Autenticação reusa os mesmos endpoints JWT + refresh do backend; o token é
  guardado com AsyncStorage e renovado automaticamente (igual ao web).
- O checkout usa endereços já cadastrados — o cadastro de endereço em si continua
  na versão web (a área de conta completa é escopo da web).
- Pagamento PIX/boleto usa o mesmo PSP fake da M7: a tela do pedido tem o botão
  "Simular pagamento aprovado" para fechar o fluxo sem app bancário.
