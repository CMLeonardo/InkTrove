'use client';

import type { ClientListItem } from '@/lib/api-client';

interface DuplicateWarningDialogProps {
  possibleDuplicates: ClientListItem[];
  onConfirm: () => void;
  onCancel: () => void;
  isSubmitting: boolean;
}

/** Alerta nao bloqueante de possivel duplicidade (FR-023): aguarda
 * confirmacao explicita antes de criar o cliente mesmo assim. */
export function DuplicateWarningDialog({
  possibleDuplicates,
  onConfirm,
  onCancel,
  isSubmitting,
}: DuplicateWarningDialogProps): JSX.Element {
  return (
    <div
      role="alertdialog"
      aria-modal="true"
      style={{
        alignItems: 'center',
        background: 'rgba(0, 0, 0, 0.6)',
        display: 'flex',
        inset: 0,
        justifyContent: 'center',
        position: 'fixed',
        zIndex: 50,
      }}
    >
      <div
        style={{
          background: 'var(--color-card)',
          border: '1px solid var(--color-border)',
          borderRadius: 'var(--radius-modal)',
          maxWidth: '480px',
          padding: 'var(--space-6)',
          width: '90%',
        }}
      >
        <h2 style={{ marginTop: 0 }}>Possivel cliente duplicado</h2>
        <p style={{ color: 'var(--color-text-secondary)' }}>
          Encontramos {possibleDuplicates.length} cliente(s) com nome, telefone, WhatsApp ou e-mail
          semelhante. Deseja cadastrar mesmo assim?
        </p>

        <ul
          style={{
            display: 'flex',
            flexDirection: 'column',
            gap: 'var(--space-2)',
            listStyle: 'none',
            margin: 0,
            padding: 0,
          }}
        >
          {possibleDuplicates.map((duplicate) => (
            <li
              key={duplicate.id}
              style={{
                background: 'var(--color-surface)',
                border: '1px solid var(--color-border)',
                borderRadius: 'var(--radius-input)',
                padding: 'var(--space-3)',
              }}
            >
              <strong>{duplicate.full_name}</strong>
              <div style={{ color: 'var(--color-text-secondary)', fontSize: '14px' }}>
                {[duplicate.phone, duplicate.whatsapp, duplicate.email]
                  .filter(Boolean)
                  .join(' | ') || 'Sem dados de contato'}
              </div>
            </li>
          ))}
        </ul>

        <div
          style={{
            display: 'flex',
            gap: 'var(--space-3)',
            justifyContent: 'flex-end',
            marginTop: 'var(--space-5)',
          }}
        >
          <button
            type="button"
            onClick={onCancel}
            disabled={isSubmitting}
            style={{
              background: 'transparent',
              border: '1px solid var(--color-border)',
              borderRadius: 'var(--radius-button)',
              color: 'var(--color-text-primary)',
              cursor: isSubmitting ? 'default' : 'pointer',
              padding: 'var(--space-2) var(--space-4)',
            }}
          >
            Cancelar
          </button>
          <button
            type="button"
            onClick={onConfirm}
            disabled={isSubmitting}
            style={{
              background: 'var(--color-primary)',
              border: 'none',
              borderRadius: 'var(--radius-button)',
              color: 'var(--color-text-primary)',
              cursor: isSubmitting ? 'default' : 'pointer',
              opacity: isSubmitting ? 0.7 : 1,
              padding: 'var(--space-2) var(--space-4)',
            }}
          >
            Cadastrar mesmo assim
          </button>
        </div>
      </div>
    </div>
  );
}
