import { useState } from 'react'
import { search } from './lib/api'
import Navbar from './components/Navbar'
import SearchBar from './components/SearchBar'
import ResultCard from './components/ResultCard'
import SourceList from './components/SourceList'
import styles from './App.module.css'

export default function App() {
  const [result, setResult] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)
  const [lastQuery, setLastQuery] = useState('')

  const handleSearch = async (query) => {
    setLoading(true)
    setError(null)
    setLastQuery(query)
    try {
      const data = await search(query)
      setResult(data)
    } catch (err) {
      setError(err.message || 'Something went wrong. Is the backend running?')
      setResult(null)
    } finally {
      setLoading(false)
    }
  }

  const hasResults = !!result

  return (
    <div className={styles.app}>
      <Navbar hasResults={hasResults} />

      {!hasResults ? (
        <div className={styles.hero}>
          <div className={styles.heroContent}>
            <div className={styles.heroText}>
              <h1 className={styles.title}>
                Search your<br />
                <span className={styles.titleAccent}>second brain.</span>
              </h1>
              <p className={styles.subtitle}>
                Ask questions across your notes, PDFs, and docs.
                <br />
                Semantic search — finds what you mean, not just what you typed.
              </p>
            </div>
            <div className={styles.heroSearch}>
              <SearchBar onSearch={handleSearch} loading={loading} compact={false} />
              {error && <p className={styles.heroError}>{error}</p>}
              <p className={styles.hint}>
                Try: "What did I write about rate limiting?" or "Summarize my notes on async patterns"
              </p>
            </div>
          </div>
        </div>
      ) : (
        <div className={styles.resultsLayout}>
          <div className={styles.resultsSearchRow}>
            <div className={styles.resultsSearchWrap}>
              <SearchBar onSearch={handleSearch} loading={loading} compact={true} />
            </div>
          </div>

          <div className={styles.resultsContainer}>
            {loading ? (
              <div className={styles.loadingState}>
                <div className={styles.loadingDots}>
                  <span /><span /><span />
                </div>
                <p className={styles.loadingText}>Searching across your notes…</p>
              </div>
            ) : error ? (
              <div className={styles.errorState}>
                <p className={styles.errorText}>{error}</p>
              </div>
            ) : (
              <>
                <div className={styles.queryLine}>
                  <span className={styles.queryLabel}>Query</span>
                  <span className={styles.queryText}>"{lastQuery}"</span>
                </div>
                <ResultCard answer={result.answer} queryTimeMs={result.queryTimeMs} />
                <SourceList sources={result.sources} />
              </>
            )}
          </div>
        </div>
      )}
    </div>
  )
}
