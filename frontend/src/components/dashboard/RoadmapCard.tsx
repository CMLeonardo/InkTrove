interface RoadmapCardProps {
  title: string;
}

/**
 * Card nao-funcional representando uma fase futura do roadmap (FR-008).
 * Deliberadamente sem onClick/href/acao real neste MVP - ver
 * docs/design-system.md secao 16 e constitution.md secao "Escopo do MVP e Roadmap".
 */
export function RoadmapCard({ title }: RoadmapCardProps): JSX.Element {
  return (
    <div
      style={{
        background: 'var(--color-card)',
        border: '1px solid var(--color-border)',
        borderRadius: 'var(--radius-card)',
        padding: 'var(--space-5)',
      }}
    >
      <span style={{ color: 'var(--color-text-secondary)', fontSize: '14px' }}>{title}</span>
    </div>
  );
}
