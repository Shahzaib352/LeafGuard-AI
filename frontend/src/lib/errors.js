// Turns a failed request into a message people can understand.
export function friendlyError(error) {
  if (!error?.status) {
    return "We could not reach LeafGuard AI. Please check your internet connection and try again.";
  }
  if (error.status === 429) {
    return error.data?.detail || "Too many attempts. Please wait a few minutes and try again.";
  }
  if (error.status >= 500) {
    return "Something went wrong on our side. Please try again in a moment.";
  }
  return error.data?.detail || "Something went wrong. Please try again.";
}
