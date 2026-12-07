interface ClientStatusBadgeProps {
  isActive: boolean;
}

export function ClientStatusBadge({ isActive }: ClientStatusBadgeProps): JSX.Element {
  return (
    <span
      style={{
        background: isActive ? 'var(--color-success)' : 'var(--color-border)',
        borderRadius: 'var(--radius-button)',
        color: isActive ? 'var(--color-background)' : 'var(--color-text-secondary)',
        fontSize: '12px',
        padding: 'var(--space-1) var(--space-3)',
      }}
    >
      {isActive ? 'Ativo' : 'Inativo'}
    </span>
  );
}
