async function loadStats() {
  const props = await hiveCall("condenser_api.get_dynamic_global_properties");
  document.getElementById("stats").innerHTML = `
    Head block: ${props.head_block_number} <br>
    Supply: ${props.current_supply}
  `;

  let list = document.getElementById("blocks");
  for (let i = 0; i < 5; i++) {
    const num = props.head_block_number - i;
    list.innerHTML += `<li><a href="block.html?num=${num}">Block ${num}</a></li>`;
  }
}
loadStats();
