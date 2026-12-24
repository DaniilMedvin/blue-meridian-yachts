// color — линейный цвет в 3D, swatch — образец на кнопке
export const hulls = [
  { id: 'night', name: 'Ночной синий', color: [0.006, 0.015, 0.045], swatch: '#14295a' },
  { id: 'pearl', name: 'Жемчужный', color: [0.7, 0.68, 0.62], swatch: '#e9e4d8' },
  { id: 'graphite', name: 'Графит', color: [0.028, 0.03, 0.034], swatch: '#43474d' },
  { id: 'green', name: 'Тёмно-зелёный', color: [0.004, 0.03, 0.018], swatch: '#14452f' },
]

// Для дерева цвет умножается на текстуру тика
export const woods = [
  { id: 'teak', name: 'Тик', color: [1, 1, 1], swatch: '#b07d4f' },
  { id: 'walnut', name: 'Орех', color: [0.36, 0.26, 0.21], swatch: '#5d3d28' },
  { id: 'oak', name: 'Светлый дуб', color: [1.5, 1.75, 2.15], swatch: '#d8c3a0' },
]

// at — момент на шкале света из scene/sky.ts
export const times = [
  { id: 'dawn', name: 'Рассвет', at: 0, swatch: '#e2a07a' },
  { id: 'day', name: 'День', at: 1, swatch: '#8fb8d8' },
  { id: 'night', name: 'Ночь', at: -1, swatch: '#1b2547' },
]

export const initialChoice = { hull: hulls[0], wood: woods[0], time: times[1] }
export type Choice = typeof initialChoice
