'use client';

import { ChangeEvent } from 'react';

interface ClientSearchInputProps {
  value: string;
  onChange: (value: string) => void;
}

/** Pesquisa por nome, telefone ou e-mail: correspondencia parcial e
 * case-insensitive (US2, FR-005) - a normalizacao acontece no backend. */
export function ClientSearchInput({ value, onChange }: ClientSearchInputProps): JSX.Element {
  function handleChange(event: ChangeEvent<HTMLInputElement>): void {
    onChange(event.target.value);
  }

  return (
    <input
      type="search"
      placeholder="Pesquisar por nome, telefone ou e-mail"
      value={value}
      onChange={handleChange}
      style={{
        background: 'var(--color-surface)',
        border: '1px solid var(--color-border)',
        borderRadius: 'var(--radius-input)',
        color: 'var(--color-text-primary)',
        padding: 'var(--space-3)',
        width: '100%',
      }}
    />
  );
}
