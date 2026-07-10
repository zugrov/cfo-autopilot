export const UPLOAD_EXTENSIONS = [
  '.xlsx',
  '.xls',
  '.csv',
  '.json',
  '.txt',
  '.md',
  '.pdf',
  '.docx',
] as const

export const UPLOAD_ACCEPT = UPLOAD_EXTENSIONS.join(',')

export function isAllowedUploadFile(file: File): boolean {
  const name = file.name.toLowerCase()
  return UPLOAD_EXTENSIONS.some((ext) => name.endsWith(ext))
}

export function uploadFormatError(filename: string): string {
  return `Формат не поддерживается. Допустимо: ${UPLOAD_EXTENSIONS.join(', ')}`
}
