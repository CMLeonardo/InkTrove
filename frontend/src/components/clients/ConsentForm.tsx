'use client';

import { FormEvent, useState } from 'react';

import { ApiError, ConsentResponse, ConsentStatus, upsertClientConsent } from '@/lib/api-client';

interface ConsentFormProps {
  clientId: string;
  initialConsent: ConsentResponse | null;
}

const CONSENT_STATUS_OPTIONS: ConsentStatus[] = ['pendente', 'aceito', 'recusado', 'revogado'];

function toDateTimeLocal(value: string | null | undefined): string {
  if (!value) return '';
  return value.slice(0, 16);
}

/** Registro do consentimento atual do cliente (US4, FR-012, FR-018): apenas
 * os 4 estados definidos na spec sao aceitos; sem historico nesta fase. */
export function ConsentForm({ clientId, initialConsent }: ConsentFormProps): JSX.Element {
  const [status, setStatus] = useState<ConsentStatus>(initialConsent?.status ?? 'pendente');
  const [consentedAt, setConsentedAt] = useState(toDateTimeLocal(initialConsent?.consented_at));
  const [termVersion, setTermVersion] = useState(initialConsent?.term_version ?? '');
  const [note, setNote] = useState(initialConsent?.note ?? '');
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [saved, setSaved] = useState(false);

  async function handleSubmit(event: FormEvent<HTMLFormElement>): Promise<void> {
    event.preventDefault();
    setIsSubmitting(true);
    setError(null);
    setSaved(false);

    try {
      await upsertClientConsent(clientId, {
        status,
        consented_at: consentedAt ? new Date(consentedAt).toISOString() : null,
        term_version: termVersion.trim() || null,
        note: note.trim() || null,
      });
      setSaved(true);
    } catch (err) {
      setError(err instanceof ApiError ? err.message : 'Nao foi possivel salvar o consentimento.');
    } finally {
      setIsSubmitting(false);
    }
  }

  const controlStyle = {
    background: 'var(--color-surface)',
    border: '1px solid var(--color-border)',
    borderRadius: 'var(--radius-input)',
    color: 'var(--color-text-primary)',
    padding: 'var(--space-3)',
  };

  return (
    <form
      onSubmit={handleSubmit}
      style={{ display: 'flex', flexDirection: 'column', gap: 'var(--space-3)' }}
    >
      <label style={{ display: 'flex', flexDirection: 'column', gap: 'var(--space-2)' }}>
        <span>Status do consentimento</span>
        <select
          value={status}
          onChange={(e) => setStatus(e.target.value as ConsentStatus)}
          style={controlStyle}
        >
          {CONSENT_STATUS_OPTIONS.map((option) => (
            <option key={option} value={option}>
              {option}
            </option>
          ))}
        </select>
      </label>

      <label style={{ display: 'flex', flexDirection: 'column', gap: 'var(--space-2)' }}>
        <span>Data/hora do consentimento</span>
        <input
          type="datetime-local"
          value={consentedAt}
          onChange={(e) => setConsentedAt(e.target.value)}
          style={controlStyle}
        />
      </label>

      <label style={{ display: 'flex', flexDirection: 'column', gap: 'var(--space-2)' }}>
        <span>Versao do termo</span>
        <input
          type="text"
          value={termVersion}
          onChange={(e) => setTermVersion(e.target.value)}
          style={controlStyle}
        />
      </label>

      <label style={{ display: 'flex', flexDirection: 'column', gap: 'var(--space-2)' }}>
        <span>Observacao</span>
        <textarea
          value={note}
          onChange={(e) => setNote(e.target.value)}
          rows={2}
          style={controlStyle}
        />
      </label>

      {error !== null && (
        <p role="alert" style={{ color: 'var(--color-error)', margin: 0 }}>
          {error}
        </p>
      )}
      {saved && <p style={{ color: 'var(--color-success)', margin: 0 }}>Consentimento salvo.</p>}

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
        {isSubmitting ? 'Salvando...' : 'Salvar consentimento'}
      </button>
    </form>
  );
}
