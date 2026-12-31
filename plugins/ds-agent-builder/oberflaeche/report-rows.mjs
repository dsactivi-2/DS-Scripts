function fieldSegment(key, isArray) {
  if (isArray) return `[${key}]`;
  if (/^[a-zA-Z_$][\w$]*$/.test(key)) return `.${key}`;
  return `[${JSON.stringify(key)}]`;
}

export function reportRows(value, path = '$') {
  if (value !== null && typeof value === 'object') {
    const entries = Object.entries(value);
    if (entries.length) {
      return entries.flatMap(([key, child]) =>
        reportRows(child, path + fieldSegment(key, Array.isArray(value))));
    }
  }
  return [[path, JSON.stringify(value)]];
}
