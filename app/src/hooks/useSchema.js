import { useState, useEffect } from 'react'
import { getSchema } from '../api/client'

export function useSchema() {
  const [schema, setSchema]   = useState(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    getSchema()
      .then(data => setSchema(data.schema))
      .catch(() => setSchema(null))
      .finally(() => setLoading(false))
  }, [])

  return { schema, loading }
}
