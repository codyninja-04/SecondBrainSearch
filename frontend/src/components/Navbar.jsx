import IndexStatus from './IndexStatus'
import styles from './Navbar.module.css'

export default function Navbar({ hasResults }) {
  return (
    <nav className={`${styles.nav} ${hasResults ? styles.compact : ''}`}>
      <span className={styles.logo}>SECOND BRAIN</span>
      <IndexStatus />
    </nav>
  )
}
