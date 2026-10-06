'use client';

import { FormEvent, useState } from 'react';

import {
  AnamnesisInput,
  AnamnesisResponse,
  ApiError,
  upsertClientAnamnesis,
} from '@/lib/api-client';

interface AnamnesisFormProps {
  clientId: string;
  initialAnamnesis: AnamnesisResponse | null;
}

const FIELDS: Array<{ name: keyof AnamnesisInput; label: string }> = [
  { name: 'allergies', label: 'Alergias informadas' },
  { name: 'skin_notes', label: 'Informacoes sobre pele' },
  { name: 'healing_notes', label: 'Informacoes sobre cicatrizacao' },
  { name: 'medications', label: 'Medicamentos informados' },
  { name: 'other_notes', label: 'Outras observacoes relevantes' },
];

/** Registro de anamnese (US4, FR-011): apenas informacoes relatadas pelo
 * cliente/tatuadora - o sistema nao interpreta nem classifica o conteudo. */
export function AnamnesisForm({ clientId, initialAnamnesis }: AnamnesisFormProps): JSX.Element {
  const [values, setValues] = useState<AnamnesisInput>({
    allergies: initialAnamnesis?.allergies ?? '',
    skin_notes: initialAnamnesis?.skin_notes ?? '',
    healing_notes: initialAnamnesis?.healing_notes ?? '',
    medications: initialAnamnesis?.medications ?? '',
    other_notes: initialAnamnesis?.other_notes ?? '',
  });
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [saved, setSaved] = useState(false);

  async function handleSubmit(event: FormEvent<HTMLFormElement>): Promise<void> {
    event.preventDefault();
    setIsSubmitting(true);
    setError(null);
    setSaved(false);

    try {
      const payload: AnamnesisInput = Object.fromEntries(
        Object.entries(values).map(([key, value]) => [key, (value as string).trim() || null]),
      );
      await upsertClientAnamnesis(clientId, payload);
      setSaved(true);
    } catch (err) {
      setError(err instanceof ApiError ? err.message : 'Nao foi possivel salvar a anamnese.');
    } finally {
      setIsSubmitting(false);
    }
  }

  return (
    <form
      onSubmit={handleSubmit}
      style={{ display: 'flex', flexDirection: 'column', gap: 'var(--space-3)' }}
    >
      {FIELDS.map(({ name, label }) => (
        <label
          key={name}
          style={{ display: 'flex', flexDirection: 'column', gap: 'var(--space-2)' }}
        >
          <span>{label}</span>
          <textarea
            value={(values[name] as string) ?? ''}
            onChange={(e) => setValues((prev) => ({ ...prev, [name]: e.target.value }))}
            rows={2}
            style={{
              background: 'var(--color-surface)',
              border: '1px solid var(--color-border)',
              borderRadius: 'var(--radius-input)',
              color: 'var(--color-text-primary)',
              padding: 'var(--space-3)',
            }}
          />
        </label>
      ))}

      {error !== null && (
        <p role="alert" style={{ color: 'var(--color-error)', margin: 0 }}>
          {error}
        </p>
      )}
      {saved && <p style={{ color: 'var(--color-success)', margin: 0 }}>Anamnese salva.</p>}

      <button
        type="submit"
        disabled={isSubmitting}
        style={{
          alignSelf: 'flex-start',
          background: 'var(--color-primary)',
          border: 'none',
          borderRadius: 'var(--radius-button)',
          color: 'var(--color-text-primary)',
          cursor: isSubmitting ? 'default' : 'pointer',
          opacity: isSubmitting ? 0.7 : 1,
          padding: 'var(--space-2) var(--space-4)',
        }}
      >
        {isSubmitting ? 'Salvando...' : 'Salvar anamnese'}
      </button>
    </form>
  );
}
