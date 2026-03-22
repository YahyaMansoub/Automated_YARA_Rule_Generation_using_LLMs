from typing import Dict, List, Any, Optional
import re
from .schemas import DynamicFeatures


def extract_dynamic_features(report_data: Dict[str, Any]) -> DynamicFeatures:
    """Extract dynamic features from a CAPE report."""
    features = DynamicFeatures()

    # Extract from behavior section
    if "behavior" in report_data and isinstance(report_data["behavior"], dict):
        behavior = report_data["behavior"]

        # URLs
        if "apistats" in behavior:
            features.urls.extend(_extract_urls_from_apistats(behavior["apistats"]))

        # Network traffic
        if "network" in behavior:
            features.domains.extend(_extract_domains_from_network(behavior["network"]))
            features.ips.extend(_extract_ips_from_network(behavior["network"]))

        # Mutexes
        if "apistats" in behavior:
            features.mutexes.extend(_extract_mutexes(behavior["apistats"]))

        # File operations
        features.dropped_files.extend(_extract_dropped_files(behavior))
        features.file_paths.extend(_extract_file_paths(behavior))

        # Registry
        if "apistats" in behavior:
            features.registry_keys.extend(_extract_registry_keys(behavior["apistats"]))

        # Process and service info
        if "summary" in behavior:
            features.service_names.extend(_extract_services(behavior["summary"]))

        # Command lines
        features.command_lines.extend(_extract_command_lines(behavior))
        features.process_names.extend(_extract_process_names(behavior))

    # Extract from static analysis
    if "static" in report_data and isinstance(report_data["static"], dict):
        static = report_data["static"]
        features.static_pe_features.extend(_extract_pe_features(static))

    # Signatures/tags
    if "signatures" in report_data and isinstance(report_data["signatures"], list):
        features.signatures.extend(_extract_signatures(report_data["signatures"]))

    # Deduplicate and clean
    features.urls = list(set(f for f in features.urls if f))
    features.domains = list(set(f for f in features.domains if f))
    features.ips = list(set(f for f in features.ips if f))
    features.mutexes = list(set(f for f in features.mutexes if f))
    features.dropped_files = list(set(f for f in features.dropped_files if f))
    features.file_paths = list(set(f for f in features.file_paths if f))
    features.registry_keys = list(set(f for f in features.registry_keys if f))
    features.service_names = list(set(f for f in features.service_names if f))
    features.command_lines = list(set(f for f in features.command_lines if f))
    features.process_names = list(set(f for f in features.process_names if f))
    features.static_pe_features = list(set(f for f in features.static_pe_features if f))
    features.signatures = list(set(f for f in features.signatures if f))

    return features


def _extract_urls_from_apistats(apistats: Dict[str, Any]) -> List[str]:
    """Extract URLs from API statistics."""
    urls = []
    for process_info in apistats.values():
        if isinstance(process_info, dict):
            for call_list in process_info.values():
                if isinstance(call_list, list):
                    for call in call_list:
                        if isinstance(call, dict):
                            args = call.get("args", {})
                            if isinstance(args, dict):
                                for value in args.values():
                                    if isinstance(value, str) and (
                                        value.startswith("http://")
                                        or value.startswith("https://")
                                    ):
                                        urls.append(value)
    return urls


def _extract_domains_from_network(network: Dict[str, Any]) -> List[str]:
    """Extract domain names from network traffic."""
    domains = []
    if "dns" in network and isinstance(network["dns"], list):
        for dns_entry in network["dns"]:
            if isinstance(dns_entry, dict):
                request = dns_entry.get("request", "")
                if request:
                    domains.append(request)
    if "http" in network and isinstance(network["http"], list):
        for http_entry in network["http"]:
            if isinstance(http_entry, dict):
                host = http_entry.get("host", "")
                if host:
                    domains.append(host)
    return domains


def _extract_ips_from_network(network: Dict[str, Any]) -> List[str]:
    """Extract IP addresses from network traffic."""
    ips = []
    if "tcp" in network and isinstance(network["tcp"], list):
        for tcp_entry in network["tcp"]:
            if isinstance(tcp_entry, dict):
                dst = tcp_entry.get("dst", "")
                if dst:
                    ips.append(dst)
    if "udp" in network and isinstance(network["udp"], list):
        for udp_entry in network["udp"]:
            if isinstance(udp_entry, dict):
                dst = udp_entry.get("dst", "")
                if dst:
                    ips.append(dst)
    if "dns" in network and isinstance(network["dns"], list):
        for dns_entry in network["dns"]:
            if isinstance(dns_entry, dict):
                answers = dns_entry.get("answers", [])
                if isinstance(answers, list):
                    for ans in answers:
                        if isinstance(ans, dict):
                            data = ans.get("data", "")
                            if data and _is_ip_address(data):
                                ips.append(data)
    return ips


def _extract_mutexes(apistats: Dict[str, Any]) -> List[str]:
    """Extract mutex names."""
    mutexes = []
    for process_info in apistats.values():
        if isinstance(process_info, dict):
            for call_list in process_info.values():
                if isinstance(call_list, list):
                    for call in call_list:
                        if isinstance(call, dict):
                            api_name = call.get("api", "").lower()
                            if "mutex" in api_name or "create" in api_name:
                                args = call.get("args", {})
                                if isinstance(args, dict):
                                    for key, value in args.items():
                                        if "mutex" in key.lower() and value:
                                            mutexes.append(str(value))
    return mutexes


def _extract_dropped_files(behavior: Dict[str, Any]) -> List[str]:
    """Extract dropped file names from dropped files section."""
    dropped = []
    if "apistats" in behavior:
        for process_info in behavior["apistats"].values():
            if isinstance(process_info, dict):
                for call_list in process_info.values():
                    if isinstance(call_list, list):
                        for call in call_list:
                            if isinstance(call, dict):
                                if "WriteFile" in call.get("api", ""):
                                    args = call.get("args", {})
                                    if isinstance(args, dict):
                                        for value in args.values():
                                            if isinstance(value, str):
                                                dropped.append(value)
    if "summary" in behavior and isinstance(behavior["summary"], dict):
        drop_list = behavior["summary"].get("files", [])
        if isinstance(drop_list, list):
            dropped.extend(drop_list)
    return dropped


def _extract_file_paths(behavior: Dict[str, Any]) -> List[str]:
    """Extract file paths from API calls."""
    paths = []
    if "apistats" in behavior:
        for process_info in behavior["apistats"].values():
            if isinstance(process_info, dict):
                for call_list in process_info.values():
                    if isinstance(call_list, list):
                        for call in call_list:
                            if isinstance(call, dict):
                                args = call.get("args", {})
                                if isinstance(args, dict):
                                    for value in args.values():
                                        if isinstance(value, str) and (
                                            "\\" in value or "/" in value
                                        ):
                                            paths.append(value)
    return paths


def _extract_registry_keys(apistats: Dict[str, Any]) -> List[str]:
    """Extract registry keys."""
    registry = []
    for process_info in apistats.values():
        if isinstance(process_info, dict):
            for call_list in process_info.values():
                if isinstance(call_list, list):
                    for call in call_list:
                        if isinstance(call, dict):
                            api_name = call.get("api", "").lower()
                            if "reg" in api_name:
                                args = call.get("args", {})
                                if isinstance(args, dict):
                                    for key, value in args.items():
                                        if value and isinstance(value, str):
                                            registry.append(value)
    return registry


def _extract_services(summary: Dict[str, Any]) -> List[str]:
    """Extract service names."""
    services = []
    if isinstance(summary, dict):
        for key in ["services", "service_names"]:
            if key in summary:
                items = summary[key]
                if isinstance(items, list):
                    services.extend(items)
                elif isinstance(items, dict):
                    services.extend(items.keys())
    return services


def _extract_command_lines(behavior: Dict[str, Any]) -> List[str]:
    """Extract command lines."""
    commands = []
    if "processtree" in behavior and isinstance(behavior["processtree"], list):
        for proc in behavior["processtree"]:
            if isinstance(proc, dict):
                cmdline = proc.get("environ", {}).get("CommandLine", "")
                if cmdline:
                    commands.append(cmdline)
    if "summary" in behavior and isinstance(behavior["summary"], dict):
        cmd_list = behavior["summary"].get("command_lines", [])
        if isinstance(cmd_list, list):
            commands.extend(cmd_list)
    return commands


def _extract_process_names(behavior: Dict[str, Any]) -> List[str]:
    """Extract process names."""
    processes = []
    if "processtree" in behavior and isinstance(behavior["processtree"], list):
        for proc in behavior["processtree"]:
            if isinstance(proc, dict):
                name = proc.get("process_name", "")
                if name:
                    processes.append(name)
    if "summary" in behavior and isinstance(behavior["summary"], dict):
        proc_list = behavior["summary"].get("processes", [])
        if isinstance(proc_list, list):
            processes.extend(proc_list)
    return processes


def _extract_pe_features(static: Dict[str, Any]) -> List[str]:
    """Extract PE file features from static analysis."""
    features = []
    if "pe" in static and isinstance(static["pe"], dict):
        pe = static["pe"]
        
        # Sections
        if "sections" in pe and isinstance(pe["sections"], list):
            for section in pe["sections"]:
                if isinstance(section, dict):
                    name = section.get("name", "")
                    if name:
                        features.append(f"section:{name}")

        # Imports
        if "imports" in pe and isinstance(pe["imports"], dict):
            for dll, imports_list in pe["imports"].items():
                if isinstance(imports_list, list):
                    for imp in imports_list:
                        if isinstance(imp, str):
                            features.append(f"import:{dll}:{imp}")

        # Exports
        if "exports" in pe and isinstance(pe["exports"], list):
            for exp in pe["exports"]:
                if isinstance(exp, dict):
                    name = exp.get("name", "")
                    if name:
                        features.append(f"export:{name}")

    return features


def _extract_signatures(signatures: List[Any]) -> List[str]:
    """Extract signature names."""
    sig_names = []
    for sig in signatures:
        if isinstance(sig, dict):
            name = sig.get("name", "")
            if name:
                sig_names.append(name)
    return sig_names


def _is_ip_address(s: str) -> bool:
    """Check if a string looks like an IP address."""
    parts = s.split(".")
    if len(parts) != 4:
        return False
    return all(part.isdigit() and 0 <= int(part) <= 255 for part in parts)
