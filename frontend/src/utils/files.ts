import { ALLOWED_UPLOAD_EXTENSIONS, MAX_UPLOAD_SIZE_BYTES } from '../api/client'

export function validateUploadFile(file: File): string | null {
  const lowerName = file.name.toLowerCase()
  const hasAllowedExtension = ALLOWED_UPLOAD_EXTENSIONS.some((extension) =>
    lowerName.endsWith(extension),
  )
  if (!hasAllowedExtension) {
    return 'Format non autorisé. Formats acceptés : PDF, TXT, PNG, JPEG.'
  }
  if (file.size === 0) {
    return 'Le fichier sélectionné est vide.'
  }
  if (file.size > MAX_UPLOAD_SIZE_BYTES) {
    return 'Fichier trop volumineux (10 Mo maximum).'
  }
  return null
}
