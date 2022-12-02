/**
 * Fetch the app options from the API.
 *
 * @returns {Promise<Array<{key: string, value: string|number|boolean}>>} The options.
 * @throws {Error} When the request fails.
 */
export async function listOptions() {
  const response = await fetch('/api/v1/options')

  if (!response.ok) {
    throw new Error(`GET /api/v1/options failed with ${response.status}`)
  }

  return response.json()
}
