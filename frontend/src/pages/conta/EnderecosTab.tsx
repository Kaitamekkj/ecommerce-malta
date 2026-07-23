import { useEffect, useState, type FormEvent } from "react";
import { ApiError } from "../../services/api";
import { contaApi } from "../../services/customer";
import type { Address, AddressInput } from "../../types/customer";

const VAZIO: AddressInput = {
  apelido: "",
  cep: "",
  logradouro: "",
  numero: "",
  complemento: null,
  bairro: "",
  cidade: "",
  uf: "",
  padrao: false,
};

export default function EnderecosTab() {
  const [enderecos, setEnderecos] = useState<Address[]>([]);
  const [form, setForm] = useState<AddressInput | null>(null);
  const [editingId, setEditingId] = useState<number | null>(null);
  const [error, setError] = useState<string | null>(null);

  const load = () => contaApi.listEnderecos().then(setEnderecos).catch(() => undefined);

  useEffect(() => {
    load();
  }, []);

  const set = (key: keyof AddressInput, value: string | boolean) =>
    setForm((f) => (f ? { ...f, [key]: value } : f));

  const submit = async (e: FormEvent) => {
    e.preventDefault();
    if (!form) return;
    setError(null);
    const payload = {
      ...form,
      cep: form.cep.replace(/\D/g, ""),
      uf: form.uf.toUpperCase(),
      complemento: form.complemento || null,
    };
    try {
      if (editingId !== null) await contaApi.updateEndereco(editingId, payload);
      else await contaApi.createEndereco(payload);
      setForm(null);
      setEditingId(null);
      load();
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Erro ao salvar endereço");
    }
  };

  const remove = async (id: number) => {
    await contaApi.deleteEndereco(id).catch(() => undefined);
    load();
  };

  return (
    <div className="tab-panel">
      {enderecos.length === 0 && !form && <p className="empty">Nenhum endereço cadastrado.</p>}

      <div className="address-list">
        {enderecos.map((addr) => (
          <div key={addr.id} className="address-card">
            <div>
              <strong>{addr.apelido}</strong> {addr.padrao && <span className="badge">Padrão</span>}
              <p>
                {addr.logradouro}, {addr.numero}
                {addr.complemento ? ` — ${addr.complemento}` : ""}
              </p>
              <p>
                {addr.bairro}, {addr.cidade}/{addr.uf} — CEP {addr.cep}
              </p>
            </div>
            <div className="address-actions">
              <button
                className="btn-secondary"
                onClick={() => {
                  setEditingId(addr.id);
                  setForm({ ...addr });
                }}
              >
                Editar
              </button>
              <button className="btn-secondary" onClick={() => remove(addr.id)}>
                Excluir
              </button>
            </div>
          </div>
        ))}
      </div>

      {form ? (
        <form className="stack" onSubmit={submit}>
          <h3>{editingId !== null ? "Editar endereço" : "Novo endereço"}</h3>
          {error && <p className="form-error">{error}</p>}
          <label className="field">
            Apelido
            <input
              value={form.apelido}
              onChange={(e) => set("apelido", e.target.value)}
              placeholder="Casa, Trabalho..."
              required
            />
          </label>
          <div className="field-row">
            <label className="field">
              CEP
              <input
                value={form.cep}
                onChange={(e) => set("cep", e.target.value)}
                placeholder="Somente números"
                required
              />
            </label>
            <label className="field">
              UF
              <input
                value={form.uf}
                onChange={(e) => set("uf", e.target.value)}
                maxLength={2}
                placeholder="SP"
                required
              />
            </label>
          </div>
          <label className="field">
            Logradouro
            <input
              value={form.logradouro}
              onChange={(e) => set("logradouro", e.target.value)}
              required
            />
          </label>
          <div className="field-row">
            <label className="field">
              Número
              <input value={form.numero} onChange={(e) => set("numero", e.target.value)} required />
            </label>
            <label className="field">
              Complemento
              <input
                value={form.complemento ?? ""}
                onChange={(e) => set("complemento", e.target.value)}
              />
            </label>
          </div>
          <div className="field-row">
            <label className="field">
              Bairro
              <input value={form.bairro} onChange={(e) => set("bairro", e.target.value)} required />
            </label>
            <label className="field">
              Cidade
              <input value={form.cidade} onChange={(e) => set("cidade", e.target.value)} required />
            </label>
          </div>
          <label className="check">
            <input
              type="checkbox"
              checked={form.padrao}
              onChange={(e) => set("padrao", e.target.checked)}
            />
            Endereço padrão
          </label>
          <div className="field-row">
            <button className="btn-primary" type="submit">
              Salvar
            </button>
            <button
              className="btn-secondary"
              type="button"
              onClick={() => {
                setForm(null);
                setEditingId(null);
                setError(null);
              }}
            >
              Cancelar
            </button>
          </div>
        </form>
      ) : (
        <button className="btn-primary" onClick={() => setForm({ ...VAZIO })}>
          Adicionar endereço
        </button>
      )}
    </div>
  );
}
