async function getJSON(url) {
  const r = await fetch(url, { headers: { "Accept": "application/json" } });
  if (!r.ok) throw new Error(await r.text());
  return r.json();
}

const $ = (id) => document.getElementById(id);

async function loadAccounts() {
  const data = await getJSON("/api/accounts");
  const sel = $("account");
  sel.innerHTML = '<option value="">Select an account…</option>';
  for (const a of data.accounts) {
    const opt = document.createElement("option");
    opt.value = a.account_id;
    opt.textContent = `${a.name} (${a.account_id})`;
    sel.appendChild(opt);
  }
}

async function onAccountChange() {
  const aid = $("account").value;
  $("region").disabled = !aid;
  $("vpc").disabled = true; $("subnet").disabled = true; $("key").disabled = true;
  $("region").innerHTML = '<option value="">Select region…</option>';
  $("vpc").innerHTML = '<option value="">Select VPC…</option>';
  $("subnet").innerHTML = '<option value="">Select Subnet…</option>';
  $("key").innerHTML = '<option value="">-- no key pair --</option>';
  if (!aid) return;

  const regions = await getJSON(`/api/regions?account_id=${encodeURIComponent(aid)}`);
  for (const r of regions.regions) {
    const opt = document.createElement("option"); opt.value = r; opt.textContent = r; $("region").appendChild(opt);
  }
}

async function onRegionChange() {
  const aid = $("account").value; const region = $("region").value;
  $("vpc").disabled = !region; $("subnet").disabled = true; $("key").disabled = true;
  $("vpc").innerHTML = '<option value="">Select VPC…</option>';
  $("subnet").innerHTML = '<option value="">Select Subnet…</option>';
  $("key").innerHTML = '<option value="">-- no key pair --</option>';
  if (!aid || !region) return;
  const vpcs = await getJSON(`/api/vpcs?account_id=${encodeURIComponent(aid)}&region=${encodeURIComponent(region)}`);
  for (const v of vpcs.vpcs) {
    const opt = document.createElement("option"); opt.value = v.vpc_id; opt.textContent = `${v.vpc_id} (${v.cidr})`; $("vpc").appendChild(opt);
  }
  const keys = await getJSON(`/api/keypairs?account_id=${encodeURIComponent(aid)}&region=${encodeURIComponent(region)}`);
  for (const k of keys.keypairs) {
    const opt = document.createElement("option"); opt.value = k; opt.textContent = k; $("key").appendChild(opt);
  }
  $("key").disabled = false;
}

async function onVpcChange() {
  const aid = $("account").value; const region = $("region").value; const vpc = $("vpc").value;
  $("subnet").disabled = !vpc;
  $("subnet").innerHTML = '<option value="">Select Subnet…</option>';
  if (!vpc) return;
  const subs = await getJSON(`/api/subnets?account_id=${encodeURIComponent(aid)}&region=${encodeURIComponent(region)}&vpc_id=${encodeURIComponent(vpc)}`);
  for (const s of subs.subnets) {
    const opt = document.createElement("option"); opt.value = s.subnet_id; opt.textContent = `${s.subnet_id} (${s.cidr}, ${s.az})`; $("subnet").appendChild(opt);
  }
}

window.addEventListener("DOMContentLoaded", () => {
  if ($("account")) {
    loadAccounts().catch(console.error);
    $("account").addEventListener("change", onAccountChange);
    $("region").addEventListener("change", onRegionChange);
    $("vpc").addEventListener("change", onVpcChange);
  }
});
