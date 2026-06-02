import { useState, useEffect, useCallback } from 'react'
import { getIndexStatus, triggerIndex } from '../lib/api'
import styles from './IndexStatus.module.css'

export default function IndexStatus() {
  const [status, setStatus] = useState(null)
  const [triggering, setTriggering] = useState(false)
  const [error, setError] = useState(false)

  const fetchStatus = useCallback(async () => {
    try {
      const data = await getIndexStatus()
      setStatus(data)
      setError(false)
    } catch {
      setError(true)
    }
  }, [])

  useEffect(() => {
    fetchStatus()
    const id = setInterval(fetchStatus, 5000)
    return () => clearInterval(id)
  }, [fetchStatus])

  const handleReindex = async () => {
    setTriggering(true)
    try {
      await triggerIndex()
      setTimeout(fetchStatus, 1000)
    } catch {
      // silent
    } finally {
      setTimeout(() => setTriggering(false), 2000)
    }
  }

  if (error) {
    return (
      <div className={styles.wrapper}>
        <span className={`${styles.dot} ${styles.offline}`} />
        <span className={styles.label}>API offline</span>
      </div>
    )
  }

  if (!status) {
    return (
      <div className={styles.wrapper}>
        <span className={`${styles.dot} ${styles.idle}`} />
        <span className={styles.label}>connecting…</span>
      </div>
    )
  }

  const isActive = status.isIndexing || triggering

  return (
    <div className={styles.wrapper}>
      <span className={`${styles.dot} ${isActive ? styles.active : styles.idle}`} />
      <span className={styles.label}>
        {isActive
          ? 'indexing…'
          : `${status.totalFiles} files · ${status.totalChunks} chunks`}
      </span>
      <button
        className={styles.reindex}
        onClick={handleReindex}
        disabled={isActive}
        title="Re-index notes folder"
      >
        {isActive ? '⟳' : 'Re-index'}
      </button>
    </div>
  )
}
