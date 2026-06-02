import styles from './ResultCard.module.css'

export default function ResultCard({ answer, queryTimeMs }) {
  return (
    <div className={styles.card}>
      <div className={styles.header}>
        <span className={styles.label}>Answer</span>
        {queryTimeMs != null && (
          <span className={styles.time}>{queryTimeMs}ms</span>
        )}
      </div>
      <div className={styles.answer}>{answer}</div>
    </div>
  )
}
