import { useEffect, useState, type FormEvent } from "react";
import { adminApi, type Coupon } from "../../services/admin";
import { ApiError } from "../../services/api";
import { formatBRL } from "../../utils/money";

export default function AdminCoupons() {
  const [cupons, setCupons] = useState<Coupon[]>([]);
  const [codigo, setCodigo] = useState("");
  const [tipo, setTipo] = useState<"percentual" | "fixo">("percentual");
  const [valor, setValor] = useState("");
  const [msg, setMsg] = useState<string | null>(null);

  const load = () => adminApi.listCupons().then(setCupons).catch(() => undefined);

  useEffect(() => {
    load();
  }, []);

  const submit = async (e: FormEvent) => {
    e.preventDefault();
    setMsg(null);
    // percentual: valor em % -> basis points; fixo: R$ -> centavos
    const num = parseFloat(valor.replace(",", "."));
    const valorInt = tipo === "percentual" ? Math.round(num * 100) : Math.round(num * 100);
    try {
      await adminApi.createCupom({ codigo: codigo.toUpperCase(), tipo, valor: valorInt, ativo: true });
      setCodigo("");
      setValor("");
      await load();
      setMsg("Cupom criado");
    } catch (err) {
      setMsg(err instanceof ApiError ? err.message : "Erro ao criar cupom");
    }
  };

  const descreverValor = (c: Coupon) =>
    c.tipo === "percentual" ? `${c.valor / 100}%` : formatBRL(c.valor);

  return (
    <>
      <h1 className="admin-title">Cupons</h1>
      {msg && <p className="form-success">{msg}</p>}

      <form className="inline-form variant-form" onSubmit={submit}>
        <input
          placeholder="CÓDIGO"
          value={codigo}
          onChange={(e) => setCodigo(e.target.value.toUpperCase())}
          required
        />
        <select value={tipo} onChange={(e) => setTipo(e.target.value as "percentual" | "fixo")}>
          <option value="percentual">Percentual (%)</option>
          <option value="fixo">Fixo (R$)</option>
        </select>
        <input
          placeholder={tipo === "percentual" ? "10" : "5,00"}
          value={valor}
          onChange={(e) => setValor(e.target.value)}
          required
        />
        <button className="btn-secondary" type="submit">
          Criar cupom
        </button>
      </form>

      <table className="admin-table">
        <thead>
          <tr>
            <th>Código</th>
            <th>Tipo</th>
            <th>Valor</th>
            <th>Usos</th>
            <th>Ativo</th>
          </tr>
        </thead>
        <tbody>
          {cupons.map((c) => (
            <tr key={c.id}>
              <td>{c.codigo}</td>
              <td>{c.tipo}</td>
              <td>{descreverValor(c)}</td>
              <td>{c.usos}</td>
              <td>{c.ativo ? "sim" : "não"}</td>
            </tr>
          ))}
          {cupons.length === 0 && (
            <tr>
              <td colSpan={5} className="empty">
                Nenhum cupom.
              </td>
            </tr>
          )}
        </tbody>
      </table>
    </>
  );
}
