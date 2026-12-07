'use client';

import { FormEvent, useState } from 'react';

import { ApiError, updateClient } from '@/lib/api-client';

interface GeneralNotesFormProps {
  clientId: string;
  initialNotes: string | null;
}

/** Campo livre de observacoes gerais sobre o cliente (US4, FR-013), editavel
 * independentemente dos demais dados cadastrais. */
export function GeneralNotesForm({ clientId, initialNotes }: GeneralNotesFormProps): JSX.Element {
  const [notes, setNotes] = useState(initialNotes ?? '');
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [saved, setSaved] = useState(false);

  async function handleSubmit(event: FormEvent<HTMLFormElement>): Promise<void> {
    event.preventDefault();
    setIsSubmitting(true);
    setError(null);
    setSaved(false);

    try {
      await updateClient(clientId, { general_notes: notes.trim() || null });
      setSaved(true);
    } catch (err) {
      setError(err instanceof ApiError ? err.message : 'Nao foi possivel salvar a observacao.');
    } finally {
      setIsSubmitting(false);
    }
  }

  return (
    <form
      onSubmit={handleSubmit}
      style={{ display: 'flex', flexDirection: 'column', gap: 'var(--space-3)' }}
    >
      <textarea
        value={notes}
        onChange={(e) => setNotes(e.target.value)}
        rows={3}
        style={{
          background: 'var(--color-surface)',
          border: '1px solid var(--color-border)',
          borderRadius: 'var(--radius-input)',
          color: 'var(--color-text-primary)',
          padding: 'var(--space-3)',
        }}
      />

      {error !== null && (
        <p role="alert" style={{ color: 'var(--color-error)', margin: 0 }}>
          {error}
        </p>
      )}
      {saved && <p style={{ color: 'var(--color-success)', margin: 0 }}>Observacao salva.</p>}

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
        {isSubmitting ? 'Salvando...' : 'Salvar observacoes'}
      </button>
    </form>
  );
}
