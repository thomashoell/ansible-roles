#!/bin/bash
# Managed by Ansible (role kvm_host): per-VM block I/O and CPU time for the node_exporter textfile collector.
# Source: `virsh domstats --raw` of running domains (libvirt API only – cheap, no RAID controller access).
# Counters are cumulative since the domain started (rate() in Prometheus handles VM restarts).
set -o pipefail
virsh -c qemu:///system domstats --list-running --raw --cpu-total --block | awk '
function out(name, labels, value) { vals[name] = vals[name] sprintf("%s{%s} %s\n", name, labels, value) }
# ns → s with full precision (the default awk number format would round large counters to 6 digits)
function sec(ns) { return sprintf("%.9f", ns / 1e9) }
/^Domain:/ { dom = $2; gsub(/\047/, "", dom); next }
{
  split($0, kv, "="); key = kv[1]; gsub(/^[ \t]+/, "", key); val = kv[2]
  if (key == "cpu.time")   out("libvirt_domain_cpu_time_seconds_total", "domain=\"" dom "\"", sec(val))
  if (key == "cpu.user")   out("libvirt_domain_cpu_user_seconds_total", "domain=\"" dom "\"", sec(val))
  if (key == "cpu.system") out("libvirt_domain_cpu_system_seconds_total", "domain=\"" dom "\"", sec(val))
  if (key ~ /^block\.[0-9]+\./) {
    split(key, p, "."); i = p[2]; field = substr(key, length("block." i ".") + 1)
    if (field == "name") { dev[dom, i] = val; next }
    d = dev[dom, i]; l = "domain=\"" dom "\",device=\"" d "\""
    if (field == "rd.bytes") out("libvirt_domain_block_read_bytes_total", l, val)
    if (field == "wr.bytes") out("libvirt_domain_block_write_bytes_total", l, val)
    if (field == "rd.reqs")  out("libvirt_domain_block_read_requests_total", l, val)
    if (field == "wr.reqs")  out("libvirt_domain_block_write_requests_total", l, val)
    if (field == "fl.reqs")  out("libvirt_domain_block_flush_requests_total", l, val)
    if (field == "rd.times") out("libvirt_domain_block_read_time_seconds_total", l, sec(val))
    if (field == "wr.times") out("libvirt_domain_block_write_time_seconds_total", l, sec(val))
    if (field == "fl.times") out("libvirt_domain_block_flush_time_seconds_total", l, sec(val))
  }
}
END {
  for (name in vals) {
    printf "# TYPE %s counter\n%s", name, vals[name]
  }
}'
