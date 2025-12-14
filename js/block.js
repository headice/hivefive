function getQueryParam(name) {
  return new URLSearchParams(window.location.search).get(name);
}

async function loadBlock() {
  const num = parseInt(getQueryParam("num"));
  const block = await hiveCall("condenser_api.get_block", [num]);
  document.getElementById("block").innerText = JSON.stringify(block, null, 2);
}
loadBlock();
