export default function AnimatedPage({ children, className = "" }) {
  return <section className={`page ${className}`}>{children}</section>;
}
