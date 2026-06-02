import styles from './SourceList.module.css'

function SourceCard({ source, index }) {
  const pct = Math.round(source.relevanceScore * 100)
  const fileName = source.file.split(/[/\\]/).pop()
  const filePath = source.file

  return (
    <div className={styles.source}>
      <div className={styles.sourceHeader}>
        <span className={styles.sourceIndex}>{index + 1}</span>
        <div className={styles.sourceMeta}>
          <span className={styles.fileName} title={filePath}>{fileName}</span>
          <span className={styles.filePath}>{filePath}</span>
        </div>
        <span className={styles.score}>{pct}%</span>
      </div>
      <p className={styles.excerpt}>{source.excerpt}</p>
      <div className={styles.scoreBar}>
        <div className={styles.scoreBarFill} style={{ width: `${pct}%` }} />
      </div>
    </div>
  )
}

export default function SourceList({ sources }) {
  if (!sources || sources.length === 0) return null

  return (
    <div className={styles.wrapper}>
      <div className={styles.heading}>
        <span className={styles.headingLabel}>Sources</span>
        <span className={styles.headingCount}>{sources.length}</span>
      </div>
      <div className={styles.grid}>
        {sources.map((src, i) => (
          <SourceCard key={`${src.file}-${i}`} source={src} index={i} />
        ))}
      </div>
    </div>
  )
}
