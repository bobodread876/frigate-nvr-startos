import { IMPOSSIBLE, VersionInfo } from '@start9labs/start-sdk'

export const current = VersionInfo.of({
  version: '0.18.4:1',
  releaseNotes: {
    en_US:
      'Set a rolling recording window, storage limit and free space reserve. Check storage health in StartOS.',
    es_ES:
      'Configura los límites de tiempo y espacio de las grabaciones y consulta el estado del disco.',
    de_DE: 'Zeit- und Speicherlimits für Aufnahmen sowie eine Speicherprüfung.',
    pl_PL: 'Limity czasu i miejsca na nagrania oraz kontrola stanu pamięci.',
    fr_FR:
      'Réglez la durée de conservation et les limites de stockage. Vérifiez l’espace disponible.',
  },
  migrations: {
    up: async ({ effects }) => {},
    down: IMPOSSIBLE,
  },
})
