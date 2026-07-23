import { NavigationContainer, DefaultTheme } from "@react-navigation/native";
import { createNativeStackNavigator } from "@react-navigation/native-stack";
import { StatusBar } from "expo-status-bar";
import { SafeAreaProvider } from "react-native-safe-area-context";
import { AuthProvider } from "./src/context/AuthContext";
import { CartProvider } from "./src/context/CartContext";
import { theme } from "./src/theme";
import CatalogScreen from "./src/screens/CatalogScreen";
import ProductScreen from "./src/screens/ProductScreen";
import CartScreen from "./src/screens/CartScreen";
import CheckoutScreen from "./src/screens/CheckoutScreen";
import OrderScreen from "./src/screens/OrderScreen";
import LoginScreen from "./src/screens/LoginScreen";

export type RootStackParamList = {
  Catalog: undefined;
  Product: { slug: string };
  Cart: undefined;
  Checkout: undefined;
  Order: { id: number };
  Login: undefined;
};

const Stack = createNativeStackNavigator<RootStackParamList>();

const navTheme = {
  ...DefaultTheme,
  dark: true,
  colors: {
    ...DefaultTheme.colors,
    background: theme.bg,
    card: theme.surface,
    text: theme.text,
    border: theme.border,
    primary: theme.primary,
  },
};

export default function App() {
  return (
    <SafeAreaProvider>
      <AuthProvider>
        <CartProvider>
          <NavigationContainer theme={navTheme}>
            <StatusBar style="light" />
            <Stack.Navigator
              screenOptions={{
                headerStyle: { backgroundColor: theme.surface },
                headerTintColor: theme.primary,
                headerTitleStyle: { color: theme.text },
                contentStyle: { backgroundColor: theme.bg },
              }}
            >
              <Stack.Screen name="Catalog" component={CatalogScreen} options={{ title: "Malta" }} />
              <Stack.Screen name="Product" component={ProductScreen} options={{ title: "Produto" }} />
              <Stack.Screen name="Cart" component={CartScreen} options={{ title: "Carrinho" }} />
              <Stack.Screen name="Checkout" component={CheckoutScreen} options={{ title: "Checkout" }} />
              <Stack.Screen name="Order" component={OrderScreen} options={{ title: "Pedido" }} />
              <Stack.Screen name="Login" component={LoginScreen} options={{ title: "Entrar" }} />
            </Stack.Navigator>
          </NavigationContainer>
        </CartProvider>
      </AuthProvider>
    </SafeAreaProvider>
  );
}
