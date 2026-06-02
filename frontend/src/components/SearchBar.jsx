import { useState, useRef, useEffect } from 'react'
import styles from './SearchBar.module.css'

export default function SearchBar({ onSearch, loading, compact }) {
  const [value, setValue] = useState('')
  const inputRef = useRef(null)

  useEffect(() => {
    if (!compact) {
      inputRef.current?.focus()
    }
  }, [compact])

  const handleSubmit = (e) => {
    e.preventDefault()
    if (value.trim() && !loading) {
      onSearch(value.trim())
    }
  }

  return (
    <form
      className={`${styles.form} ${compact ? styles.compact : ''}`}
      onSubmit={handleSubmit}
    >
      <div className={styles.inputWrapper}>
        <svg className={styles.icon} viewBox="0 0 20 20" fill="none">
          <circle cx="9" cy="9" r="6" stroke="currentColor" strokeWidth="1.5" />
          <path d="M13.5 13.5L17 17" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" />
        </svg>
        <input
          ref={inputRef}
          className={styles.input}
          type="text"
          value={value}
          onChange={(e) => setValue(e.target.value)}
          placeholder="Ask anything about your notes…"
          disabled={loading}
          autoComplete="off"
          spellCheck={false}
        />
        {loading && <span className={styles.spinner} />}
        {!loading && value.trim() && (
          <button type="submit" className={styles.submit}>
            <svg viewBox="0 0 16 16" fill="none">
              <path d="M3 8h10M9 4l4 4-4 4" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round" />
            </svg>
          </button>
        )}
      </div>
    </form>
  )
}
