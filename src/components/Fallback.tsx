import { Component, type ReactNode } from 'react'

// Сцена не загрузилась или WebGL упал: под ней уже лежит готовый кадр
export default class Fallback extends Component<{ children: ReactNode }, { failed: boolean }> {
  state = { failed: false }
  static getDerivedStateFromError() {
    return { failed: true }
  }
  render() {
    return this.state.failed ? null : this.props.children
  }
}
