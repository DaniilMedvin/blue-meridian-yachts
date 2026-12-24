import { Component, type ReactNode } from 'react'

type Props = { children: ReactNode; onFail?: () => void }

// Сцена не загрузилась или WebGL упал: под ней уже лежит готовый кадр
export default class Fallback extends Component<Props, { failed: boolean }> {
  state = { failed: false }
  static getDerivedStateFromError() {
    return { failed: true }
  }
  componentDidCatch() {
    this.props.onFail?.()
  }
  render() {
    return this.state.failed ? null : this.props.children
  }
}
