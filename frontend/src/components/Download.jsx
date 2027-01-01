const API = 'http://127.0.0.1:5001'

export default function Download({ kind, id, children }) {
  return <a href={`${API}/api/export/${kind}?id=${id}`}>{children}</a>
}