'use client';

import { FormEvent, useState } from 'react';

import type { ClientDetailResponse } from '@/lib/api-client';

export interface ClientFormValues {
  full_name: string;
  social_name: string;
  birth_date: string;
  phone: string;
  whatsapp: string;
  email: string;
  address: string;
  city: string;
  state: string;
  general_notes: string;
}

const EMPTY_VALUES: ClientFormValues = {
  full_name: '',
  social_name: '',
  birth_date: '',
  phone: '',
  whatsapp: '',
  email: '',
  address: '',
  city: '',
  state: '',
  general_notes: '',
};

function toFormValues(client?: ClientDetailResponse | null): ClientFormValues {
  if (!client) return EMPTY_VALUES;
  return {
    full_name: client.full_name,
    social_name: client.social_name ?? '',
    birth_date: client.birth_date ?? '',
    phone: client.phone ?? '',
    whatsapp: client.whatsapp ?? '',
    email: client.email ?? '',
    address: client.address ?? '',
    city: client.city ?? '',
    state: client.state ?? '',
    general_notes: client.general_notes ?? '',
  };
}

export interface ClientFormPayload {
  full_name: string;
  social_name: string | null;
  birth_date: string | null;
  phone: string | null;
  whatsapp: string | null;
  email: string | null;
  address: string | null;
  city: string | null;
  state: string | null;
  general_notes: string | null;
}

/** Converte campos vazios em null (o backend trata string vazia e ausencia
 * de forma diferente para campos opcionais). O resultado e compativel tanto
 * com ClientCreateInput (US1) quanto com ClientUpdateInput (US5). */
export function toClientPayload(values: ClientFormValues): ClientFormPayload {
  return {
    full_name: values.full_name.trim(),
    social_name: values.social_name.trim() || null,
    birth_date: values.birth_date || null,
    phone: values.phone.trim() || null,
    whatsapp: values.whatsapp.trim() || null,
    email: values.email.trim() || null,
    address: values.address.trim() || null,
    city: values.city.trim() || null,
    state: values.state.trim() || null,
    general_notes: values.general_notes.trim() || null,
  };
}

interface FieldProps {
  label: string;
  name: keyof ClientFormValues;
  value: string;
  onChange: (name: keyof ClientFormValues, value: string) => void;
  type?: string;
  required?: boolean;
  multiline?: boolean;
}

function Field({
  label,
  name,
  value,
  onChange,
  type = 'text',
  required,
  multiline,
}: FieldProps): JSX.Element {
  const controlStyle = {
    background: 'var(--color-surface)',
    border: '1px solid var(--color-border)',
    borderRadius: 'var(--radius-input)',
    color: 'var(--color-text-primary)',
    padding: 'var(--space-3)',
  };

  return (
    <label style={{ display: 'flex', flexDirection: 'column', gap: 'var(--space-2)' }}>
      <span>
        {label}
        {required ? ' *' : ''}
      </span>
      {multiline ? (
        <textarea
          name={name}
          value={value}
          required={required}
          rows={3}
          onChange={(e) => onChange(name, e.target.value)}
          style={controlStyle}
        />
      ) : (
        <input
          type={type}
          name={name}
          value={value}
          required={required}
          onChange={(e) => onChange(name, e.target.value)}
          style={controlStyle}
        />
      )}
    </label>
  );
}

interface ClientFormProps {
  initialClient?: ClientDetailResponse | null;
  submitLabel: string;
  isSubmitting: boolean;
  error?: string | null;
  onSubmit: (values: ClientFormValues) => void | Promise<void>;
}

/** Formulario reutilizavel de dados pessoais/contato: cadastro (US1, apenas
 * full_name obrigatorio) e edicao (US5). */
export function ClientForm({
  initialClient,
  submitLabel,
  isSubmitting,
  error,
  onSubmit,
}: ClientFormProps): JSX.Element {
  const [values, setValues] = useState<ClientFormValues>(() => toFormValues(initialClient));

  function handleChange(name: keyof ClientFormValues, value: string): void {
    setValues((prev) => ({ ...prev, [name]: value }));
  }

  async function handleSubmit(event: FormEvent<HTMLFormElement>): Promise<void> {
    event.preventDefault();
    await onSubmit(values);
  }

  return (
    <form
      onSubmit={handleSubmit}
      style={{ display: 'flex', flexDirection: 'column', gap: 'var(--space-4)' }}
    >
      <Field
        label="Nome completo"
        name="full_name"
        value={values.full_name}
        onChange={handleChange}
        required
      />
      <Field
        label="Nome social / apelido"
        name="social_name"
        value={values.social_name}
        onChange={handleChange}
      />
      <Field
        label="Data de nascimento"
        name="birth_date"
        type="date"
        value={values.birth_date}
        onChange={handleChange}
      />
      <Field label="Telefone" name="phone" value={values.phone} onChange={handleChange} />
      <Field label="WhatsApp" name="whatsapp" value={values.whatsapp} onChange={handleChange} />
      <Field
        label="E-mail"
        name="email"
        type="email"
        value={values.email}
        onChange={handleChange}
      />
      <Field label="Endereco" name="address" value={values.address} onChange={handleChange} />
      <Field label="Cidade" name="city" value={values.city} onChange={handleChange} />
      <Field label="Estado (UF)" name="state" value={values.state} onChange={handleChange} />
      <Field
        label="Observacoes gerais"
        name="general_notes"
        value={values.general_notes}
        onChange={handleChange}
        multiline
      />

      {error !== null && error !== undefined && (
        <p role="alert" style={{ color: 'var(--color-error)', margin: 0 }}>
          {error}
        </p>
      )}

      <button
        type="submit"
        disabled={isSubmitting}
        style={{
          background: 'var(--color-primary)',
          border: 'none',
          borderRadius: 'var(--radius-button)',
          color: 'var(--color-text-primary)',
          cursor: isSubmitting ? 'default' : 'pointer',
          opacity: isSubmitting ? 0.7 : 1,
          padding: 'var(--space-3)',
        }}
      >
        {isSubmitting ? 'Salvando...' : submitLabel}
      </button>
    </form>
  );
}
