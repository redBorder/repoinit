%global debug_package %{nil}

Name: serf
Version: %{__version}
Release: %{__release}%{?dist}
Summary: package for serf, a service discovery and orchestation solution

Group: System Environment/Base
License: MPL-2.0
URL: https://github.com/hashicorp/serf
Source0: https://github.com/hashicorp/serf/archive/v%{version}/serf-%{version}.tar.gz
# A reload (SIGHUP) drops every tag and empties the tags file when tags_file is
# used (hashicorp/serf#445, open since 2017)
Patch0: serf-reload-keep-tags-file.patch

BuildRequires: golang >= 1.26
BuildRequires: git

%description
Serf is a decentralized solution for service discovery and orchestration that is lightweight, highly available, and fault tolerant.

%prep
%autosetup -p1 -n serf-%{version}

%build
# Upstream publishes no binaries since 0.8.2: the agent is built from the source.
# The Go modules are downloaded during the build (the sdk9 mock has networking)
export CGO_ENABLED=0
export GOTOOLCHAIN=local
export GOPATH=%{_builddir}/gopath
export GOFLAGS="-mod=mod -trimpath -modcacherw"
go build -ldflags "-s -w -X github.com/hashicorp/serf/version.Version=%{version} -X github.com/hashicorp/serf/version.VersionPrerelease=" -o bin/serf ./cmd/serf

%install
install -D -m 755 bin/serf %{buildroot}%{_bindir}/serf
# Serf >= 0.8 speaks protocol 5 by default, but 0.7.0 only accepts protocols 2-4:
# with protocol 5 an upgraded manager cannot join the managers that still run
# 0.7.0 ("delegate protocol version (5) is incompatible: [2, 4]"). Keep protocol 4
# (fully supported by 0.11) so that the managers can be upgraded one by one and
# a new manager can join a cluster that has not been upgraded yet.
mkdir -p %{buildroot}%{_sysconfdir}/serf
echo '{"protocol": 4}' > %{buildroot}%{_sysconfdir}/serf/00protocol.json

%check
bin/serf version | head -1 | grep -qE "^(Serf v)?%{version}$"

%files
%defattr(0755,root,root)
%{_bindir}/serf
%attr(0644,root,root) %config(noreplace) %{_sysconfdir}/serf/00protocol.json
%license LICENSE

%changelog
* Thu Dec 03 2026 Miguel Negrón <manegron@redborder.com> - 0.11.0-1
- Update to 0.11.0, built from the source (upstream has no binaries since 0.8.2)
- License is MPL-2.0
- Pin the agent protocol to 4 (/etc/serf/00protocol.json), compatible with 0.7.0
- Keep the tags of the tags file on reload (hashicorp/serf#445)

* Thu Jul 07 2016 Juan J. Prieto <jjprieto@redborder.com> - 0.7.0-1
- first spec version
