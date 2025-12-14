const HIVE_API = "https://api.hive.blog";

async function hiveCall(method, params = []) {
  const response = await fetch(HIVE_API, {
    method: "POST",
    body: JSON.stringify({
      jsonrpc: "2.0",
      id: 1,
      method,
      params,
    }),
  });
  const json = await response.json();
  return json.result;
}
