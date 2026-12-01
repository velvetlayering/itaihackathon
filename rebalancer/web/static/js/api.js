// Thin wrapper around fetch. Every failure becomes an Error with a message
// that can be shown to the user.

async function request(path, options) {
  let response;
  try {
    response = await fetch(path, options);
  } catch {
    throw new Error("The server does not answer. Check that it is running, then try again.");
  }
  if (!response.ok) {
    let detail = "";
    try {
      const body = await response.json();
      detail = Array.isArray(body.detail)
        ? body.detail.map((item) => item.msg).join("; ")
        : body.detail;
    } catch {
      // The body is not JSON, so the status code has to be enough.
    }
    throw new Error(detail || `The server returned error ${response.status}.`);
  }
  return response.json();
}

export const get = (path) => request(path);

export const post = (path, body = {}) =>
  request(path, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
