// Enumerate u8 inputs. This model does not invoke the Rattle or AnTT toolchain.
export function check(impl, spec) {
  if (!['max', 'first', 'cap'].includes(impl) || !['lower', 'exact'].includes(spec)) {
    throw new TypeError('请选择有效的实现和契约')
  }
  let failed = 0
  let first = null
  for (let x = 0; x <= 255; x++) {
    for (let y = 0; y <= 255; y++) {
      const result = impl === 'cap' ? 255 : impl === 'first' ? x : Math.max(x,y)
      if (result < x || result < y || (spec === 'exact' && result !== x && result !== y)) {
        failed++
        first ??= [x, y, result]
      }
    }
  }
  return { failed, first }
}
