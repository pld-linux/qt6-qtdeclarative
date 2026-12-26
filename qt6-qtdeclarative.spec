# Note on packaging .cmake files for plugins:
# Base Qt6${component}Config.cmake file includes all existing Qt6${component}_*Plugin.cmake
# files, which trigger check for presence of plugin module in filesystem.
# Thus, for plugins separated into subpackages, we package plugins .cmake file
# together with module, and the rest of .cmake files in appropriate -devel subpackage.
#
# TODO:
# - lipi bcond/BRs?
# - -doc/-doc-qch mess: make packages per library (then split qt6-doc and qt6-doc-qch) or per submodule (like in qt5)?
# - move files out of Qt6Qml/Qt6Qml-devel to packages they belong to
# - build qtopenapi component (BR: maven)
#
# Conditional build:
# -- build targets
%bcond_without	doc				# Documentation
%bcond_without	qt3d				# Qt 3d
%bcond_without	qtquick3d			# Qt Quick3d
%bcond_without	qtquick3dphysics		# Qt Quick3d Physics
%bcond_with	qtwebengine			# Qt WebView WebEngine plugin
# -- features
%bcond_without	cups				# CUPS printing support
%bcond_with	directfb			# DirectFB platform support
%bcond_without	egl				# EGL (EGLFS, minimal EGL) platform support
%bcond_with	fbx				# Autodesk FBX SDK support (proprietary)
%bcond_without	gtk				# GTK+ theme integration
%bcond_without	kerberos5			# KRB5 GSSAPI Support
%bcond_without	kms				# KMS platform support
%bcond_without	libinput			# libinput support
%bcond_with	opengl_desktop			# Use "desktop" OpenGL API
%bcond_without	openxr				# XR devices support
%bcond_with	gles				# Use OpenGL ES API
%bcond_without	pch				# pch (pre-compiled headers) in qmake
%bcond_without	statx				# build without statx()
%bcond_with	systemd				# logging to journald
%bcond_without	tslib				# tslib support
# -- databases
%bcond_without	mysql				# MySQL plugin
%bcond_without	odbc				# unixODBC plugin
%bcond_without	pgsql				# PostgreSQL plugin
%bcond_without	sqlite3				# SQLite3 plugin
%bcond_without	ibase				# ibase (InterBase/Firebird) plugin
%bcond_with	ibmdb2				# IBM DB2 support
%bcond_with	oci				# OCI (Oracle) support
# -- SIMD CPU instructions
%bcond_with	sse2				# use SSE2 instructions
%bcond_with	sse3				# use SSE3 instructions (since: Intel middle Pentium4, AMD Athlon64)
%bcond_with	ssse3				# use SSSE3 instructions (Intel since Core2, Via Nano)
%bcond_with	sse41				# use SSE4.1 instructions (Intel since middle Core2)
%bcond_with	sse42				# use SSE4.2 instructions (the same)
%bcond_with	avx				# use AVX instructions (Intel since Sandy Bridge, AMD since Bulldozer)
%bcond_with	avx2				# use AVX2 instructions (Intel since Haswell)
# -- build system
%bcond_with	samurai				# use ninja instead of samurai
%bcond_with	bootstrap			# bootstrap build

%if %{with bootstrap}
%undefine	with_qtwebengine
%endif

%ifnarch %{ix86} %{x8664} x32 sparc sparcv9 alpha ppc
%undefine	with_ibase
%endif
%ifarch	athlon
%define		with_3dnow	1
%endif
%ifarch athlon pentium3 pentium4 %{x8664} x32
%define		with_mmx	1
%endif
%ifarch pentium4 %{x8664} x32
%define		with_sse2	1
%endif
# QTBUG-36129
%ifnarch %{arm} aarch64
%define		with_red_reloc	1
%endif
%ifnarch %{x8664} aarch64
%undefine	with_qtwebengine
%endif
%if %{without qtquick3d}
%undefine	with_qtquick3dphysics
%endif
%ifarch %{x86_with_sse} %{arm_with_neon}
%define		with_simd	1
%endif
%ifnarch %{x86_with_sse2} %{arm_with_neon}
%undefine	with_qtquick3dphysics
%endif
%ifarch x32
%undefine	with_qtquick3dphysics
%endif
%define		specflags	%{!?with_simd:-DDISABLE_SIMD -DPFFFT_SIMD_DISABLE}

# cmake autogen (moc/uic/rcc) spawns many threads per job; on high-core
# machines this exhausts RLIMIT_NPROC and aborts the build. Cap to 16.
%define		_smp_ncpus_max	16

%define		icu_abi		78
%define		next_icu_abi	%(echo $((%{icu_abi} + 1)))

%if %{without opengl_desktop} && %{without gles}
%ifarch %{arm} aarch64
%define		with_gles		1
%else
%define		with_opengl_desktop	1
%endif
%endif

%ifarch %{x8664} aarch64 armv7hl armv7hnl pentium4
%define		with_qml_jit	1
%endif

%if %{without qtquick3d}
%undefine	with_openxr
%endif

Summary:	The Qt6 Declarative libraries
Summary(pl.UTF-8):	Biblioteki Qt6 Declarative
Name:		qt6-qtdeclarative
Version:	6.12.1
Release:	0.1
License:	LGPL v3 or GPL v2 or GPL v3 or commercial
Group:		X11/Libraries
Source0:	https://download.qt.io/official_releases/qt/6.12/%{version}/submodules/qtdeclarative-everywhere-src-%{version}.tar.xz
# Source0-md5:	b533715d0ad1745ddcc287f29129b143
URL:		https://www.qt.io/
%{?with_directfb:BuildRequires:	DirectFB-devel}
BuildRequires:	EGL-devel
%{?with_ibase:BuildRequires:	Firebird-devel}
BuildRequires:	GConf2-devel
%if %{with kms}
BuildRequires:	Mesa-libgbm-devel
%endif
BuildRequires:	OpenGL-devel
%if %{with kms} || %{with gles}
BuildRequires:	OpenGLESv2-devel
%endif
%{?with_gles:BuildRequires:	OpenGLESv3-devel}
%{?with_openxr:BuildRequires:	OpenXR-devel >= 1.0.29}
%{?with_qtwebengine:BuildRequires:	Qt6WebEngine-devel}
BuildRequires:	Vulkan-Loader-devel
BuildRequires:	alsa-lib-devel
%if %{with qt3d} || %{with qtquick3d}
BuildRequires:	assimp-devel >= 5
%endif
BuildRequires:	at-spi2-core-devel
BuildRequires:	bluez-libs-devel
# qdoc
BuildRequires:	clang-devel
BuildRequires:	cmake >= 3.22
%{?with_cups:BuildRequires:	cups-devel >= 1.4}
BuildRequires:	dbus-devel >= 1.2
BuildRequires:	double-conversion-devel
%{?with_fbx:BuildRequires:	fbxsdk-devel}
BuildRequires:	ffmpeg-devel
BuildRequires:	flite-devel
BuildRequires:	fontconfig-devel
BuildRequires:	freetype-devel >= 2.2.0
%{?with_pch:BuildRequires:	gcc >= 5:4.0}
BuildRequires:	gdb
BuildRequires:	glib2-devel >= 1:2.32.0
BuildRequires:	grpc-devel
BuildRequires:	gstreamer-devel >= 1.0
BuildRequires:	gstreamer-gl-devel >= 1.0
BuildRequires:	gstreamer-plugins-bad-devel >= 1.0
BuildRequires:	gstreamer-plugins-base-devel >= 1.0
%{?with_gtk:BuildRequires:	gtk+3-devel >= 3.6}
BuildRequires:	gypsy-devel
BuildRequires:	harfbuzz-devel >= 4.3.0
BuildRequires:	harfbuzz-subset-devel >= 4.3.0
%{?with_kerberos5:BuildRequires:	heimdal-devel}
BuildRequires:	hunspell-devel
%{?with_ibmdb2:BuildRequires:	ibm-db2-clidriver-devel}
BuildRequires:	jasper-devel
BuildRequires:	lcms2-devel
BuildRequires:	libb2-devel
%if %{with kms}
BuildRequires:	libdrm-devel
%endif
# see dependency on libicu version below
BuildRequires:	libicu-devel < %{next_icu_abi}
BuildRequires:	libicu-devel >= %{icu_abi}
%{?with_libinput:BuildRequires:	libinput-devel}
BuildRequires:	libjpeg-devel
BuildRequires:	libmng-devel
BuildRequires:	libpng-devel >= 2:1.6.0
BuildRequires:	libstdc++-devel >= 6:10
BuildRequires:	liburing-devel
BuildRequires:	libva-devel
BuildRequires:	libwebp-devel
BuildRequires:	libxcb-devel >= 1.12
BuildRequires:	libxml2-devel
BuildRequires:	minizip-devel
BuildRequires:	mtdev-devel
%{?with_mysql:BuildRequires:	mysql-devel}
%{!?with_samurai:BuildRequires:	ninja >= 1.7.2}
BuildRequires:	openssl-devel >= 1.1.1
BuildRequires:	opus-devel >= 1.3.1
%{?with_oci:BuildRequires:	oracle-instantclient-devel}
BuildRequires:	pciutils-devel
BuildRequires:	pcre2-16-devel >= 10.20
BuildRequires:	pcsc-lite-devel
BuildRequires:	pipewire-devel >= 0.3
BuildRequires:	pkgconfig
BuildRequires:	poppler-cpp-devel
%{?with_pgsql:BuildRequires:	postgresql-devel}
BuildRequires:	protobuf-c-devel
BuildRequires:	protobuf-devel
BuildRequires:	pulseaudio-devel
BuildRequires:	python3 >= 1:3.8
BuildRequires:	python3-devel-tools
BuildRequires:	python3-html5lib
BuildRequires:	python3-modules >= 1:3.8
BuildRequires:	re2-devel >=  20230601
BuildRequires:	rpm-build >= 4.6
BuildRequires:	rpmbuild(macros) >= 2.047
%{?with_samurai:BuildRequires:	samurai}
BuildRequires:	sed >= 4.0
BuildRequires:	snappy-devel
BuildRequires:	speech-dispatcher-devel
%{?with_sqlite3:BuildRequires:	sqlite3-devel}
%{?with_systemd:BuildRequires:	systemd-devel}
BuildRequires:	tar >= 1:1.22
%{?with_tslib:BuildRequires:	tslib-devel}
BuildRequires:	udev-devel
%{?with_odbc:BuildRequires:	unixODBC-devel >= 2.3.0}
BuildRequires:	wayland-devel >= 1.15
BuildRequires:	xcb-util-cursor-devel >= 0.1.1
BuildRequires:	xcb-util-devel >= 0.1.1
BuildRequires:	xcb-util-image-devel >= 0.3.9
BuildRequires:	xcb-util-keysyms-devel >= 0.3.9
BuildRequires:	xcb-util-renderutil-devel >= 0.3.9
BuildRequires:	xcb-util-wm-devel >= 0.3.9
BuildRequires:	xorg-lib-libICE-devel
BuildRequires:	xorg-lib-libSM-devel
BuildRequires:	xorg-lib-libX11-devel
BuildRequires:	xorg-lib-libXcursor-devel
BuildRequires:	xorg-lib-libXext-devel
BuildRequires:	xorg-lib-libXfixes-devel
BuildRequires:	xorg-lib-libXi-devel
BuildRequires:	xorg-lib-libXinerama-devel
BuildRequires:	xorg-lib-libXrandr-devel
BuildRequires:	xorg-lib-libXrender-devel >= 0.6
BuildRequires:	xorg-lib-libxkbcommon-devel >= 0.9.0
BuildRequires:	xorg-lib-libxkbcommon-x11-devel >= 0.9.0
BuildRequires:	xz
BuildRequires:	zlib-devel >= 1.0.8
BuildRequires:	zstd-devel >= 1.3
BuildRequires:	Qt6Core-devel
BuildRequires:	Qt6Gui-devel
BuildRequires:	Qt6Network-devel
BuildRequires:	Qt6ShaderTools-devel
BuildRequires:	Qt6Svg-devel
BuildRequires:	qt6-qtshadertools
# qml: Core Gui Qml Widgets
# qmlcachegen: Core Qml[+Compiler]
# qmleasing: Core Gui Qml Quick Widgets
# qmlformat: Core Qml[+Compiler]
# qmlimportscanner: Core Qml[+Compiler]
# qmljsrootgen: Core Qml
# qmllint: Core Qml[+Compiler]
# qmlplugindump: Core Gui Qml Widgets
# qmlpreview: Core Network
# qmlprofiler: Core Network
# qmlscene: Core Gui Qml Quick Widgets
# qmltestrunner: Core Quick[Test]
# qmltime: Core Gui Qml Quick
# qmltyperegistrar: Core
# svgtoqml: Core Gui Qml Quick[+Shapes] Svg
Requires:	Qt6Core = %{version}
Requires:	Qt6Gui = %{version}
Requires:	Qt6Network = %{version}
Requires:	Qt6Qml = %{version}
Requires:	Qt6Quick = %{version}
Requires:	Qt6Svg = %{version}
Requires:	Qt6Widgets = %{version}
BuildRoot:	%{tmpdir}/%{name}-%{version}-root-%(id -u -n)

%define		_enable_debug_packages	0

%define		filterout	-flto

%define		qt6dir		%{_libdir}/qt6

%description
This package contains Qt6 Declarative tools.

%description -l pl.UTF-8
Ten pakiet zawiera narzędzia Qt6 Declarative.

%package -n Qt6Qml
Summary:	Qt6 Qml libraries
Summary(pl.UTF-8):	Biblioteki Qt6 Qml
Group:		Libraries
# Qt6LabsAnimation: Core Qml
# Qt6LabsFolderListModel: Core Qml
# Qt6LabsQmlModels: Core Qml QmlModels
# Qt6LabsSettings: Core Qml
# Qt6Qml: Core Network
# Qt6QmlCompiler: Core Qml
# Qt6QmlCore: Core Qml
# Qt6QmlLocalStorage: Core Qml Sql
# Qt6QmlModels: Core Qml
# Qt6QmlNetwork: Core Network Qml
# Qt6QmlWorkerScript: Core Network Qml
# Qt6QmlXmlListModel: Core Network Qml
# Qt6StateMachine: Core Gui [FIXME: part of scxml]
# Qt6StateMachineQml: Core Qml StateMachine [FIXME: part of scxml]
Requires:	Qt6Core = %{version}
Requires:	Qt6Concurrent = %{version}
Requires:	Qt6Network = %{version}
Requires:	Qt6Sql = %{version}
# FIXME: move Qt6StateMachine
Requires:	Qt6Gui = %{version}

%description -n Qt6Qml
The Qt6 QML module provides a framework for developing applications
and libraries with the QML language. It defines and implements the
language and engine infrastructure, and provides an API to enable
application developers to extend the QML language with custom types
and integrate QML code with JavaScript and C++. The Qt6 QML module
provides both a QML API and a C++ API.

%description -n Qt6Qml -l pl.UTF-8
Moduł Qt6 Qml dostarcza szkielet do tworzenia aplikacji i bibliotek
przy użyciu języka QML. Moduł definiuje i implementuje język oraz
silnik, a także udostąpnia API pozwalające programistom rozszerzać
język QML o własne typy oraz integrować kod w języku QML z
JavaScriptem i C++. Moduł Qt6 QML udostępnia API zarówno dla języka
QML, jak i C++.

%package -n Qt6Qml-devel
Summary:	Qt6 Qml libraries - development files
Summary(pl.UTF-8):	Biblioteki Qt6 Qml - pliki programistyczne
Group:		Development/Libraries
# Qt6LabsAnimation: Qml Quick
# Qt6LabsFolderListModel: Core Qml QmlModels
# Qt6LabsQmlModels: Qml QmlModels
# Qt6LabsSettings: Core Qml
# Qt6Qml: Core Network QmlIntegration
# Qt6QmlCompiler: Core Qml
# Qt6QmlCore: Core Qml
# Qt6QmlIntegration: Core
# Qt6QmlLocalStorage: Core Qml Sql
# Qt6QmlModels: Core Qml
# Qt6QmlNetwork: Core Network Qml
# Qt6QmlWorkerScript: Core Qml
# Qt6QmlXmlListModel: Core Qml
# Qt6StateMachine: Core Gui [FIXME: not here, belongs to scxml]
# Qt6StateMachineQml: Core Qml StateMachine [FIXME: not here, belongs to scxml]
Requires:	Qt6Core-devel = %{version}
Requires:	Qt6Concurrent-devel = %{version}
Requires:	Qt6Network-devel = %{version}
Requires:	Qt6Qml = %{version}
Requires:	Qt6Sql-devel = %{version}

%description -n Qt6Qml-devel
Qt6 Qml libraries - development files.

%description -n Qt6Qml-devel -l pl.UTF-8
Biblioteki Qt6 Qml - pliki programistyczne.

%package -n Qt6Qml-doc
Summary:	Qt6 Declarative documentation in HTML format
Summary(pl.UTF-8):	Dokumentacja do bibliotek Qt6 Declarative w formacie HTML
Group:		Documentation
Requires:	qt6-doc-common = %{version}
BuildArch:	noarch

%description -n Qt6Qml-doc
Qt6 Declarative documentation in HTML format.

%description -n Qt6Qml-doc -l pl.UTF-8
Dokumentacja do bibliotek Qt6 Declarative w formacie HTML.

%package -n Qt6Qml-doc-qch
Summary:	Qt6 Declarative documentation in QCH format
Summary(pl.UTF-8):	Dokumentacja do bibliotek Qt6 Declarative w formacie QCH
Group:		Documentation
Requires:	qt6-doc-common = %{version}
BuildArch:	noarch

%description -n Qt6Qml-doc-qch
Qt6 Declarative documentation in QCH format.

%description -n Qt6Qml-doc-qch -l pl.UTF-8
Dokumentacja do bibliotek Qt6 Declarative w formacie QCH.

%package -n Qt6Quick
Summary:	Qt6 Quick libraries
Summary(pl.UTF-8):	Biblioteki Qt6 Quick
Group:		X11/Libraries
# Qt6LabsSharedImage: Core Gui Qml Quick
# Qt6LabsWavefrontMesh: Core Gui Qml Quick
# Qt6Quick: Core Gui Network OpenGL Qml QmlModels
# Qt6QuickControls2: Core Gui Qml Quick QuickTemplates2
# Qt6QuickControls2Basic: Core Gui Qml QuickTemplates2
# Qt6QuickControls2BasicStyleImpl: Core Gui Qml Quick QuickControls2Impl
# Qt6QuickControls2Fusion: Core Gui Qml Quick
# Qt6QuickControls2FusionStyleImpl: Core Gui Qml Quick
# Qt6QuickControls2Imagine: Core Gui Qml Quick QuickControls2 QuickTemplates2
# Qt6QuickControls2ImagineStyleImpl: Core Qml
# Qt6QuickControls2Impl: Core Gui Qml Quick QuickTemplates2
# Qt6QuickControls2Material: Core Gui Qml QuickControls2 QuickTemplates2
# Qt6QuickControls2MaterialStyleImpl: Core Gui Qml Quick QuickControls2Impl QuickTemplates2
# Qt6QuickControls2Universal: Core Gui Qml QuickControls2 QuickTemplates2
# Qt6QuickControls2UniversalStyleImpl: Core Gui Qml Quick QuickControls2Impl
# Qt6QuickDialogs2: Core Gui Qml Quick QuickDialogs2QuickImpl QuickDialogs2Utils
# Qt6QuickDialogs2QuickImpl: Core Gui Qml Quick QuickControls2Impl QuickDialogs2Utils QuickTemplates2
# Qt6QuickDialogs2Utils: Core Gui
# Qt6QuickEffects: Core Gui Qml Quick
# Qt6QuickLayouts: Core Gui Qml Quick
# Qt6QuickParticles: Core Gui Qml Quick
# Qt6QuickShapes: Core Gui Qml Quick
# Qt6QuickTemplates2: Core Gui Qml QmlModels Quick
# Qt6QuickTest: Core Gui Qml Quick Test
# Qt6QuickTimeline: Core Gui Qml Quick
# Qt6QuickTimelineBlendTrees: Core Gui Qml Quick QuickTimeline
# Qt6QuickWidgets: Core Gui Qml Quick Widgets
Requires:	Qt6Core = %{version}
Requires:	Qt6Gui = %{version}
Requires:	Qt6Network = %{version}
Requires:	Qt6OpenGL = %{version}
Requires:	Qt6Qml = %{version}
Requires:	Qt6Test = %{version}
Requires:	Qt6Widgets = %{version}

%description -n Qt6Quick
The Qt6 Quick module is the standard library for writing QML
applications. While the Qt6 QML module provides the QML engine and
language infrastructure, the Qt6 Quick module provides all the basic
types necessary for creating user interfaces with QML. It provides a
visual canvas and includes types for creating and animating visual
components, receiving user input, creating data models and views and
delayed object instantiation.

The Qt6 Quick module provides both a QML API which supplies QML types
for creating user interfaces with the QML language, and a C++ API for
extending QML applications with C++ code.

%description -n Qt6Quick -l pl.UTF-8
Moduł Qt6 Quick to biblioteka standardowa do pisania aplikacji QML.
Sam moduł Qt6 QML dostarcza silnik i infrastrukturę języka, natomiast
moduł Qt6 Quick udostępnia wszystkie podstawowe typy niezbędne do
tworzenia interfejsu użytkownika przy użyciu języka QML. Udostępnia
graficzne "płótno", zawiera typy do tworzenia i animowania komponentów
graficznych, odczytu wejścia od użytkownika, tworzenia modeli i
widoków danych oraz opóźnionych instancji obiektów.

Moduł Qt6 Quick dostarcza API zarówno dla języka QML, zapewniające
typy QML do tworzenia interfejsów użytkownika w języku QML, jak i dla
języka C++ do rozszerzania aplikacji QML przy użyciu kodu w C++.

%package -n Qt6Quick-devel
Summary:	Qt6 Qml libraries - development files
Summary(pl.UTF-8):	Biblioteki Qt6 Qml - pliki programistyczne
Group:		X11/Development/Libraries
# Qt6LabsSharedImage: Core Gui Quick
# Qt6LabsWavefrontMesh: Core Gui Quick
# Qt6Quick: Core Gui OpenGL Qml QmlModels
# Qt6QuickControls2: Core Gui Quick
# Qt6QuickControls2Impl: Core Gui Quick
# Qt6QuickDialogs2: Core Gui Quick
# Qt6QuickDialogs2QuickImpl: Core Gui Quick
# Qt6QuickDialogs2Utils: Core
# Qt6QuickLayouts: Core Gui Qml Quick
# Qt6QuickTemplates2: Core Gui QmlModels Quick
# Qt6QuickTest: Core Test
# Qt6QuickTimeline: Core Qml Quick
# Qt6QuickTimelineBlendTrees: Core Qml Quick QuickTimeline
# Qt6QuickWidgets: Core Gui Qml Quick Widgets
# bin/qmldom: Core Qml QmlCompiler
# bin/qmlls: Core JsonRpc LanguageServer Qml QmlCompiler [FIXME: part of qtlanguageserver, not qtdeclarative]
# bin/qmltc: Core Qml QmlCompiler
Requires:	Qt6Core-devel = %{version}
Requires:	Qt6Gui-devel = %{version}
Requires:	Qt6Network-devel = %{version}
Requires:	Qt6OpenGL-devel = %{version}
Requires:	Qt6Qml-devel = %{version}
Requires:	Qt6Quick = %{version}
Requires:	Qt6Test-devel = %{version}
Requires:	Qt6Widgets-devel = %{version}
# for qmlcachegen (to be verified if really required)
Requires:	qt6-qtdeclarative = %{version}

%description -n Qt6Quick-devel
Qt6 Qml libraries - development files.

%description -n Qt6Quick-devel -l pl.UTF-8
Biblioteki Qt6 Qml - pliki programistyczne.

%package -n Qt6Quick-doc
Summary:	Qt6 Declarative documentation in HTML format
Summary(pl.UTF-8):	Dokumentacja do bibliotek Qt6 Declarative w formacie HTML
Group:		Documentation
Requires:	qt6-doc-common = %{version}
BuildArch:	noarch

%description -n Qt6Quick-doc
Qt6 Declarative documentation in HTML format.

%description -n Qt6Quick-doc -l pl.UTF-8
Dokumentacja do bibliotek Qt6 Declarative w formacie HTML.

%package -n Qt6Quick-doc-qch
Summary:	Qt6 Declarative documentation in QCH format
Summary(pl.UTF-8):	Dokumentacja do bibliotek Qt6 Declarative w formacie QCH
Group:		Documentation
Requires:	qt6-doc-common = %{version}
BuildArch:	noarch

%description -n Qt6Quick-doc-qch
Qt6 Declarative documentation in QCH format.

%description -n Qt6Quick-doc-qch -l pl.UTF-8
Dokumentacja do bibliotek Qt6 Declarative w formacie QCH.

%prep
%setup -q -n qtdeclarative-everywhere-src-%{version}

%build
# Make sure arg-less sub-invocations will follow our parallel build setting
export CMAKE_BUILD_PARALLEL_LEVEL="%__jobs"
%{?with_samurai:export SAMUFLAGS="%{_smp_mflags}"}
export VERBOSE=1
export CFLAGS="%{rpmcflags}"
export CXXFLAGS="%{rpmcxxflags}"
export LDFLAGS="%{rpmldflags}"

%cmake -B build \
	-GNinja \
	%{?with_ibmdb2:-DDB2_INCLUDE_DIR=%{_libdir}/clidriver/include} \
	-DBUILD_SHARED_LIBS=ON \
	-DBUILD_WITH_PCH=%{__ON_OFF pch} \
	-DBUILD_qt3d=%{__ON_OFF qt3d} \
	-DBUILD_qtquick3d=%{__ON_OFF qtquick3d} \
	-DBUILD_qtquick3dphysics=%{__ON_OFF qtquick3dphysics} \
	-DBUILD_qtwebengine=OFF \
	%{?with_samurai:-DCMAKE_MAKE_PROGRAM:FILEPATH=/usr/bin/samu} \
	-DCMAKE_INSTALL_PREFIX=%{_prefix} \
	-DINSTALL_ARCHDATADIR=%{qt6dir} \
	-DINSTALL_BINDIR=%{qt6dir}/bin \
	-DINSTALL_LIBDIR=%{_libdir} \
	-DINSTALL_LIBEXECDIR=%{qt6dir}/libexec \
	-DINSTALL_DATADIR=%{_datadir}/qt6 \
	-DINSTALL_DOCDIR=%{_docdir}/qt6-doc \
	-DINSTALL_INCLUDEDIR=%{_includedir}/qt6 \
	-DINSTALL_EXAMPLESDIR=%{_examplesdir}/qt6 \
	-DINSTALL_MKSPECSDIR=%{qt6dir}/mkspecs \
	-DINSTALL_PLUGINSDIR=%{qt6dir}/plugins \
	-DINSTALL_QMLDIR=%{qt6dir}/qml \
	-DINSTALL_SYSCONFDIR=%{_sysconfdir}/qt6 \
	-DINSTALL_TRANSLATIONSDIR=%{_datadir}/qt6/translations \
	%{?with_samurai:-DNinja_EXECUTABLE:FILEPATH=/usr/bin/samu} \
	%{?with_oci:-DOracle_INCLUDE_DIR=%{_includedir}/oracle/client} \
	-DQT_BUILD_EXAMPLES=OFF \
	-DQT_DISABLE_RPATH=TRUE \
	-DQT_FEATURE_accessibility=ON \
	-DQT_FEATURE_avx2=%{__ON_OFF avx2} \
	-DQT_FEATURE_avx=%{__ON_OFF avx} \
	-DQT_FEATURE_cups=%{__ON_OFF cups} \
	-DQT_FEATURE_dbus_linked=ON \
	-DQT_FEATURE_directfb=%{__ON_OFF directfb} \
	-DQT_FEATURE_eglfs=%{__ON_OFF egl} \
	-DQT_FEATURE_enable_new_dtags=ON \
	-DQT_FEATURE_fontconfig=ON \
	-DQT_FEATURE_glib=ON \
	-DQT_FEATURE_gtk3=%{__ON_OFF gtk} \
	-DQT_FEATURE_icu=ON \
	-DQT_FEATURE_journald=%{__ON_OFF systemd} \
	-DQT_FEATURE_kms=%{__ON_OFF kms} \
	-DQT_FEATURE_libinput=%{__ON_OFF libinput} \
	-DQT_FEATURE_opengl_desktop=%{__ON_OFF opengl_desktop} \
	-DQT_FEATURE_opengles2=%{__ON_OFF gles} \
	-DQT_FEATURE_openssl_linked=ON \
	-DQT_FEATURE_qml_jit=%{__ON_OFF qml_jit} \
	-DQT_FEATURE_quick3dxr_openxr=%{__ON_OFF openxr} \
	-DQT_FEATURE_reduce_relocations=%{__ON_OFF red_reloc} \
	-DQT_FEATURE_relocatable=OFF \
	-DQT_FEATURE_rpath=OFF \
	-DQT_FEATURE_separate_debug_info=OFF \
	-DQT_FEATURE_sql_db2=%{__ON_OFF ibmdb2} \
	-DQT_FEATURE_sql_ibase=%{__ON_OFF ibase} \
	-DQT_FEATURE_sql_mysql=%{__ON_OFF mysql} \
	-DQT_FEATURE_sql_oci=%{__ON_OFF oci} \
	-DQT_FEATURE_sql_odbc=%{__ON_OFF odbc} \
	-DQT_FEATURE_sql_psql=%{__ON_OFF pgsql} \
	-DQT_FEATURE_sql_sqlite=%{__ON_OFF sqlite3} \
	-DQT_FEATURE_sse2=%{__ON_OFF sse2} \
	-DQT_FEATURE_sse3=%{__ON_OFF sse3} \
	-DQT_FEATURE_sse4_1=%{__ON_OFF sse41} \
	-DQT_FEATURE_sse4_2=%{__ON_OFF sse42} \
	-DQT_FEATURE_ssse3=%{__ON_OFF ssse3} \
	-DQT_FEATURE_statx=%{__ON_OFF statx} \
	-DQT_FEATURE_system_doubleconversion=ON \
	-DQT_FEATURE_system_freetype=ON \
	-DQT_FEATURE_system_harfbuzz=ON \
	-DQT_FEATURE_system_jpeg=ON \
	-DQT_FEATURE_system_libjpeg=ON \
	-DQT_FEATURE_system_libpng=ON \
	%{?with_openxr:-DQT_FEATURE_system_openxr=ON} \
	-DQT_FEATURE_system_pcre2=ON \
	-DQT_FEATURE_system_png=ON \
	-DQT_FEATURE_system_sqlite=ON \
	-DQT_FEATURE_system_zlib=ON \
	-DQT_FEATURE_tslib=%{__ON_OFF tslib} \
	-DQT_FEATURE_use_gold_linker=ON \
	-DQT_FEATURE_xcb=ON \
	-DQT_FEATURE_xcb_sm=ON \
	-DQT_FEATURE_xkbcommon=ON \
	-DQT_FEATURE_movie=ON \
	-DQT_FEATURE_ssl=ON \
	-DQT_FEATURE_quick_vectorimage=ON \
	-DQT_NO_FEATURE_AUTO_RESET=ON \
	-DQT_GENERATE_SBOM:BOOL=OFF

%{__cmake} --build build --verbose %{_smp_mflags}

%if %{with doc}
export QT_PLUGIN_PATH="$(pwd)/build/qtbase/%{_lib}/qt6/plugins"
%{__cmake} --build build --target docs --verbose %{_smp_mflags}
%endif

%install
rm -rf $RPM_BUILD_ROOT
install -d $RPM_BUILD_ROOT{%{_sysconfdir}/qt6,%{_bindir},%{_pkgconfigdir},%{qt6dir}/libexec}

# for QtSolutions (qtlockedfile, qtsingleapplication, etc)
install -d $RPM_BUILD_ROOT%{_includedir}/qt6/QtSolutions

DESTDIR=$RPM_BUILD_ROOT %{__cmake} --install build/

%if %{with doc}
DESTDIR=$RPM_BUILD_ROOT %{__cmake} --build build/ --target install_docs

# win32 only
%{__rm} -r $RPM_BUILD_ROOT%{_docdir}/qt6-doc/activeqt*
%{__rm} -r $RPM_BUILD_ROOT%{_docdir}/qt6-doc/qtdoc/activeqt*
%{__rm} -r $RPM_BUILD_ROOT%{_docdir}/qt6-doc/qtdoc/qt-activex*

# qtopenapi component not built yet (TODO)
%{__rm} -r $RPM_BUILD_ROOT%{_docdir}/qt6-doc/qtopenapi
%{__rm} $RPM_BUILD_ROOT%{_docdir}/qt6-doc/qtopenapi.qch
%endif

# junk
%{__rm} -r $RPM_BUILD_ROOT%{_libdir}/objects-PLD

# kill unnecessary -L%{_libdir} from *.prl, *.pc
%{__sed} -i -e "s,-L%{_libdir} \?,,g" \
	$RPM_BUILD_ROOT%{_libdir}/*.prl \
	$RPM_BUILD_ROOT%{_pkgconfigdir}/*.pc

# symlinks in system bin dir
cd $RPM_BUILD_ROOT%{_bindir}
for prog in \
qml \
qmlcontextpropertydump \
qmleasing \
qmlformat \
qmllint \
qmlplugindump \
qmlpreview \
qmlprofiler \
qmlscene \
qmltime ; do
	ln -sf ../%{_lib}/qt6/bin/${prog} ${prog}-qt6
done
for prog in \
qmlaotstats \
qmlcachegen \
qmlimportscanner \
qmltyperegistrar \
; do
	ln -sf ../%{_lib}/qt6/libexec/${prog} ${prog}-qt6
done
cd -

install -d $RPM_BUILD_ROOT%{_examplesdir}/qt6
for dir in qt* ; do
	[ -d $dir/examples ] || continue
	mkdir -p $RPM_BUILD_ROOT%{_examplesdir}/qt6/$dir
	cp -a $dir/examples/* $RPM_BUILD_ROOT%{_examplesdir}/qt6/$dir/
done

# find_lang --with-qm supports only PLD qt3/qt4 specific %{_localedir}/*/LC_MESSAGES layout
find_qt6_qm()
{
	name="$1"
	find $RPM_BUILD_ROOT%{_datadir}/qt6/translations -name "${name}_*.qm" | \
		sed -e "s:^$RPM_BUILD_ROOT::" \
		    -ne 's:\(.*/'$name'_\)\([a-z][a-z][a-z]\?\)\(_[A-Z][A-Z]\)\?\(\.qm\)$:%lang(\2\3) \1\2\3\4:p'
}

echo '%defattr(644,root,root,755)' > qtbase.lang
echo '%defattr(644,root,root,755)' > assistant.lang
echo '%defattr(644,root,root,755)' > designer.lang
echo '%defattr(644,root,root,755)' > linguist.lang
echo '%defattr(644,root,root,755)' > qt_help.lang
echo '%defattr(644,root,root,755)' > qtconnectivity.lang
echo '%defattr(644,root,root,755)' > qtdeclarative.lang
echo '%defattr(644,root,root,755)' > qtlocation.lang
echo '%defattr(644,root,root,755)' > qtmultimedia.lang
echo '%defattr(644,root,root,755)' > qtserialport.lang
echo '%defattr(644,root,root,755)' > qtwebsockets.lang
%if %{with doc}
find_qt6_qm qt >> qtbase.lang
find_qt6_qm qtbase >> qtbase.lang
find_qt6_qm assistant >> assistant.lang
find_qt6_qm designer >> designer.lang
find_qt6_qm linguist >> linguist.lang
find_qt6_qm qt_help >> qt_help.lang
find_qt6_qm qtconnectivity >> qtconnectivity.lang
find_qt6_qm qtdeclarative >> qtdeclarative.lang
find_qt6_qm qtlocation >> qtlocation.lang
find_qt6_qm qtmultimedia >> qtmultimedia.lang
find_qt6_qm qtserialport >> qtserialport.lang
find_qt6_qm qtwebsockets >> qtwebsockets.lang
%endif

install -d $RPM_BUILD_ROOT%{qt6dir}/plugins/styles

%clean
rm -rf $RPM_BUILD_ROOT

%post	-n Qt6Qml -p /sbin/ldconfig
%postun	-n Qt6Qml -p /sbin/ldconfig

%post	-n Qt6Quick -p /sbin/ldconfig
%postun	-n Qt6Quick -p /sbin/ldconfig

%files
%defattr(644,root,root,755)
%{_bindir}/qmlaotstats-qt6
%{_bindir}/qmlcachegen-qt6
%{_bindir}/qmlcontextpropertydump-qt6
%{_bindir}/qmleasing-qt6
%{_bindir}/qmlformat-qt6
%{_bindir}/qmlimportscanner-qt6
%{_bindir}/qmllint-qt6
%{_bindir}/qmlplugindump-qt6
%{_bindir}/qmlpreview-qt6
%{_bindir}/qmlprofiler-qt6
%{_bindir}/qml-qt6
%{_bindir}/qmlscene-qt6
%{_bindir}/qmltime-qt6
%{_bindir}/qmltyperegistrar-qt6
%attr(755,root,root) %{qt6dir}/bin/qml
%attr(755,root,root) %{qt6dir}/bin/qmlcontextpropertydump
%attr(755,root,root) %{qt6dir}/bin/qmleasing
%attr(755,root,root) %{qt6dir}/bin/qmlformat
%attr(755,root,root) %{qt6dir}/bin/qmllint
%attr(755,root,root) %{qt6dir}/bin/qmlplugindump
%attr(755,root,root) %{qt6dir}/bin/qmlpreview
%attr(755,root,root) %{qt6dir}/bin/qmlprofiler
%attr(755,root,root) %{qt6dir}/bin/qmlscene
%attr(755,root,root) %{qt6dir}/bin/qmltime
%attr(755,root,root) %{qt6dir}/bin/svgtoqml
%attr(755,root,root) %{qt6dir}/libexec/qmlaotstats
%attr(755,root,root) %{qt6dir}/libexec/qmlcachegen
%attr(755,root,root) %{qt6dir}/libexec/qmlimportscanner
%attr(755,root,root) %{qt6dir}/libexec/qmljsrootgen
%attr(755,root,root) %{qt6dir}/libexec/qmltyperegistrar

%files -n Qt6Qml -f qtdeclarative.lang
%defattr(644,root,root,755)
%{_libdir}/libQt6LabsAnimation.so.*.*.*
%ghost %{_libdir}/libQt6LabsAnimation.so.6
%{_libdir}/libQt6LabsFolderListModel.so.*.*.*
%ghost %{_libdir}/libQt6LabsFolderListModel.so.6
%{_libdir}/libQt6LabsPlatform.so.*.*.*
%ghost %{_libdir}/libQt6LabsPlatform.so.6
%{_libdir}/libQt6LabsQmlModels.so.*.*.*
%ghost %{_libdir}/libQt6LabsQmlModels.so.6
%{_libdir}/libQt6LabsSettings.so.*.*.*
%ghost %{_libdir}/libQt6LabsSettings.so.6
%{_libdir}/libQt6LabsSynchronizer.so.*.*.*
%ghost %{_libdir}/libQt6LabsSynchronizer.so.6
%{_libdir}/libQt6Qml.so.*.*.*
%ghost %{_libdir}/libQt6Qml.so.6
%{_libdir}/libQt6QmlCompiler.so.*.*.*
%ghost %{_libdir}/libQt6QmlCompiler.so.6
%{_libdir}/libQt6QmlCore.so.*.*.*
%ghost %{_libdir}/libQt6QmlCore.so.6
%{_libdir}/libQt6QmlMeta.so.*.*.*
%ghost %{_libdir}/libQt6QmlMeta.so.6
%{_libdir}/libQt6QmlModels.so.*.*.*
%ghost %{_libdir}/libQt6QmlModels.so.6
%{_libdir}/libQt6QmlNetwork.so.*.*.*
%ghost %{_libdir}/libQt6QmlNetwork.so.6
%{_libdir}/libQt6QmlWorkerScript.so.*.*.*
%ghost %{_libdir}/libQt6QmlWorkerScript.so.6
%{_libdir}/libQt6QmlLocalStorage.so.*.*.*
%ghost %{_libdir}/libQt6QmlLocalStorage.so.6
%{_libdir}/libQt6QmlXmlListModel.so.*.*.*
%ghost %{_libdir}/libQt6QmlXmlListModel.so.6

%dir %{qt6dir}/plugins/qmllint
%{qt6dir}/plugins/qmllint/libqdslintplugin.so
%{qt6dir}/plugins/qmllint/libquicklintplugin.so
# loaded from src/qml/debugger/{qqmldebugserver,qqmlinspectorservice}.cpp
%dir %{qt6dir}/plugins/qmltooling
%{qt6dir}/plugins/qmltooling/libqmldbg_debugger.so
%{qt6dir}/plugins/qmltooling/libqmldbg_local.so
%{qt6dir}/plugins/qmltooling/libqmldbg_messages.so
%{qt6dir}/plugins/qmltooling/libqmldbg_native.so
%{qt6dir}/plugins/qmltooling/libqmldbg_nativedebugger.so
%{qt6dir}/plugins/qmltooling/libqmldbg_profiler.so
%{qt6dir}/plugins/qmltooling/libqmldbg_quickeventreplay.so
%{qt6dir}/plugins/qmltooling/libqmldbg_server.so
%{qt6dir}/plugins/qmltooling/libqmldbg_tcp.so

%dir %{qt6dir}/qml

%dir %{qt6dir}/qml/QML
%{qt6dir}/qml/QML/plugins.qmltypes
%{qt6dir}/qml/QML/qmldir

%dir %{qt6dir}/qml/QmlTime
%{qt6dir}/qml/QmlTime/qmldir
%{qt6dir}/qml/QmlTime/qmltime.qmltypes

%dir %{qt6dir}/qml/Qt
%dir %{qt6dir}/qml/Qt/labs
%dir %{qt6dir}/qml/Qt/labs/animation
%{qt6dir}/qml/jsroot.qmltypes

%{qt6dir}/qml/Qt/labs/animation/liblabsanimationplugin.so
%{qt6dir}/qml/Qt/labs/animation/plugins.qmltypes
%{qt6dir}/qml/Qt/labs/animation/qmldir

%dir %{qt6dir}/qml/Qt/labs/folderlistmodel
%{qt6dir}/qml/Qt/labs/folderlistmodel/libqmlfolderlistmodelplugin.so
%{qt6dir}/qml/Qt/labs/folderlistmodel/plugins.qmltypes
%{qt6dir}/qml/Qt/labs/folderlistmodel/qmldir

%dir %{qt6dir}/qml/Qt/labs/platform
%{qt6dir}/qml/Qt/labs/platform/liblabsplatformplugin.so
%{qt6dir}/qml/Qt/labs/platform/plugins.qmltypes
%{qt6dir}/qml/Qt/labs/platform/qmldir

%dir %{qt6dir}/qml/Qt/labs/qmlmodels
%{qt6dir}/qml/Qt/labs/qmlmodels/plugins.qmltypes
%{qt6dir}/qml/Qt/labs/qmlmodels/qmldir
%{qt6dir}/qml/Qt/labs/qmlmodels/liblabsmodelsplugin.so

%dir %{qt6dir}/qml/Qt/labs/settings
%{qt6dir}/qml/Qt/labs/settings/libqmlsettingsplugin.so
%{qt6dir}/qml/Qt/labs/settings/plugins.qmltypes
%{qt6dir}/qml/Qt/labs/settings/qmldir

%dir %{qt6dir}/qml/Qt/labs/synchronizer
%{qt6dir}/qml/Qt/labs/synchronizer/liblabssynchronizerplugin.so
%{qt6dir}/qml/Qt/labs/synchronizer/plugins.qmltypes
%{qt6dir}/qml/Qt/labs/synchronizer/qmldir

%dir %{qt6dir}/qml/QtCore
%{qt6dir}/qml/QtCore/libqtqmlcoreplugin.so
%{qt6dir}/qml/QtCore/plugins.qmltypes
%{qt6dir}/qml/QtCore/qmldir

%dir %{qt6dir}/qml/QtNetwork
%{qt6dir}/qml/QtNetwork/libqmlnetworkplugin.so
%{qt6dir}/qml/QtNetwork/plugins.qmltypes
%{qt6dir}/qml/QtNetwork/qmldir

%dir %{qt6dir}/qml/QtQml
%{qt6dir}/qml/QtQml/libqmlplugin.so
%{qt6dir}/qml/QtQml/plugins.qmltypes
%{qt6dir}/qml/QtQml/qmldir

%dir %{qt6dir}/qml/QtQml/Models
%{qt6dir}/qml/QtQml/Models/libmodelsplugin.so
%{qt6dir}/qml/QtQml/Models/plugins.qmltypes
%{qt6dir}/qml/QtQml/Models/qmldir
%{qt6dir}/qml/builtins.qmltypes

%dir %{qt6dir}/qml/QtQml/WorkerScript
%{qt6dir}/qml/QtQml/WorkerScript/libworkerscriptplugin.so
%{qt6dir}/qml/QtQml/WorkerScript/plugins.qmltypes
%{qt6dir}/qml/QtQml/WorkerScript/qmldir

%dir %{qt6dir}/qml/QtQml/XmlListModel
%{qt6dir}/qml/QtQml/XmlListModel/libqmlxmllistmodelplugin.so
%{qt6dir}/qml/QtQml/XmlListModel/plugins.qmltypes
%{qt6dir}/qml/QtQml/XmlListModel/qmldir

%files -n Qt6Qml-devel
%defattr(644,root,root,755)
%{_libdir}/libQt6LabsAnimation.so
%{_libdir}/libQt6LabsFolderListModel.so
%{_libdir}/libQt6LabsPlatform.so
%{_libdir}/libQt6LabsQmlModels.so
%{_libdir}/libQt6LabsSettings.so
%{_libdir}/libQt6LabsSynchronizer.so
%{_libdir}/libQt6Qml.so
%{_libdir}/libQt6QmlCompiler.so
%{_libdir}/libQt6QmlCore.so
%{_libdir}/libQt6QmlMeta.so
%{_libdir}/libQt6QmlModels.so
%{_libdir}/libQt6QmlNetwork.so
%{_libdir}/libQt6QmlWorkerScript.so
%{_libdir}/libQt6QmlLocalStorage.so
%{_libdir}/libQt6QmlXmlListModel.so
# static-only
%{_libdir}/libQt6PacketProtocol.a
%{_libdir}/libQt6QmlDebug.a
%{_libdir}/libQt6QmlDom.a
%{_libdir}/libQt6QmlFormat.a
%{_libdir}/libQt6QmlToolingSettings.a
%{_libdir}/libQt6QmlTypeRegistrar.a
%{_libdir}/libQt6Qmltc.a
%{_libdir}/libQt6LabsAnimation.prl
%{_libdir}/libQt6LabsFolderListModel.prl
%{_libdir}/libQt6LabsPlatform.prl
%{_libdir}/libQt6LabsQmlModels.prl
%{_libdir}/libQt6LabsSettings.prl
%{_libdir}/libQt6LabsSynchronizer.prl
%{_libdir}/libQt6PacketProtocol.prl
%{_libdir}/libQt6Qml.prl
%{_libdir}/libQt6QmlCompiler.prl
%{_libdir}/libQt6QmlCore.prl
%{_libdir}/libQt6QmlDebug.prl
%{_libdir}/libQt6QmlDom.prl
%{_libdir}/libQt6QmlFormat.prl
%{_libdir}/libQt6QmlLocalStorage.prl
%{_libdir}/libQt6QmlMeta.prl
%{_libdir}/libQt6QmlModels.prl
%{_libdir}/libQt6QmlNetwork.prl
%{_libdir}/libQt6QmlToolingSettings.prl
%{_libdir}/libQt6QmlTypeRegistrar.prl
%{_libdir}/libQt6QmlWorkerScript.prl
%{_libdir}/libQt6QmlXmlListModel.prl
%{_libdir}/libQt6Qmltc.prl
%{_includedir}/qt6/QtLabsAnimation
%{_includedir}/qt6/QtLabsFolderListModel
%{_includedir}/qt6/QtLabsPlatform
%{_includedir}/qt6/QtLabsQmlModels
%{_includedir}/qt6/QtLabsSettings
%{_includedir}/qt6/QtLabsSynchronizer
%{_includedir}/qt6/QtPacketProtocol
%{_includedir}/qt6/QtQml
%{_includedir}/qt6/QtQmlCompiler
%{_includedir}/qt6/QtQmlCore
%{_includedir}/qt6/QtQmlDebug
%{_includedir}/qt6/QtQmlDom
%{_includedir}/qt6/QtQmlFormat
%{_includedir}/qt6/QtQmlIntegration
%{_includedir}/qt6/QtQmlLocalStorage
%{_includedir}/qt6/QtQmlMeta
%{_includedir}/qt6/QtQmlModels
%{_includedir}/qt6/QtQmlNetwork
%{_includedir}/qt6/QtQmlToolingSettings
%{_includedir}/qt6/QtQmlTypeRegistrar
%{_includedir}/qt6/QtQmlWorkerScript
%{_includedir}/qt6/QtQmlXmlListModel
%{_includedir}/qt6/QtQmltc
%{_pkgconfigdir}/Qt6LabsAnimation.pc
%{_pkgconfigdir}/Qt6LabsFolderListModel.pc
%{_pkgconfigdir}/Qt6LabsPlatform.pc
%{_pkgconfigdir}/Qt6LabsQmlModels.pc
%{_pkgconfigdir}/Qt6LabsSettings.pc
%{_pkgconfigdir}/Qt6LabsSynchronizer.pc
%{_pkgconfigdir}/Qt6Qml.pc
%{_pkgconfigdir}/Qt6QmlCompiler.pc
%{_pkgconfigdir}/Qt6QmlCore.pc
%{_pkgconfigdir}/Qt6QmlIntegration.pc
%{_pkgconfigdir}/Qt6QmlLocalStorage.pc
%{_pkgconfigdir}/Qt6QmlMeta.pc
%{_pkgconfigdir}/Qt6QmlModels.pc
%{_pkgconfigdir}/Qt6QmlNetwork.pc
%{_pkgconfigdir}/Qt6QmlWorkerScript.pc
%{_pkgconfigdir}/Qt6QmlXmlListModel.pc
%{_libdir}/cmake/Qt6BuildInternals/StandaloneTests/QtDeclarativeTestsConfig.cmake
%{_libdir}/cmake/Qt6LabsAnimation
%{_libdir}/cmake/Qt6LabsAnimationPrivate
%{_libdir}/cmake/Qt6LabsFolderListModel
%{_libdir}/cmake/Qt6LabsFolderListModelPrivate
%{_libdir}/cmake/Qt6LabsPlatform
%{_libdir}/cmake/Qt6LabsPlatformPrivate
%{_libdir}/cmake/Qt6LabsQmlModels
%{_libdir}/cmake/Qt6LabsQmlModelsPrivate
%{_libdir}/cmake/Qt6LabsSettings
%{_libdir}/cmake/Qt6LabsSettingsPrivate
%{_libdir}/cmake/Qt6LabsSynchronizer
%{_libdir}/cmake/Qt6LabsSynchronizerPrivate
%{_libdir}/cmake/Qt6PacketProtocolPrivate
%{_libdir}/cmake/Qt6Qml
%{_libdir}/cmake/Qt6QmlPrivate
%{_libdir}/cmake/Qt6QmlCompiler
%{_libdir}/cmake/Qt6QmlCompilerPrivate
%{_libdir}/cmake/Qt6QmlCore
%{_libdir}/cmake/Qt6QmlCorePrivate
%{_libdir}/cmake/Qt6QmlDebugPrivate
%{_libdir}/cmake/Qt6QmlDomPrivate
%{_libdir}/cmake/Qt6QmlFormatPrivate
%{_libdir}/cmake/Qt6QmlImportScanner
%{_libdir}/cmake/Qt6QmlIntegration
%{_libdir}/cmake/Qt6QmlLocalStorage
%{_libdir}/cmake/Qt6QmlLocalStoragePrivate
%{_libdir}/cmake/Qt6QmlMeta
%{_libdir}/cmake/Qt6QmlMetaPrivate
%{_libdir}/cmake/Qt6QmlModels
%{_libdir}/cmake/Qt6QmlModelsPrivate
%{_libdir}/cmake/Qt6QmlNetwork
%{_libdir}/cmake/Qt6QmlNetworkPrivate
%{_libdir}/cmake/Qt6QmlTypeRegistrarPrivate
%{_libdir}/cmake/Qt6QmlToolingSettingsPrivate
%{_libdir}/cmake/Qt6QmlTools
%{_libdir}/cmake/Qt6QmlWorkerScript
%{_libdir}/cmake/Qt6QmlWorkerScriptPrivate
%{_libdir}/cmake/Qt6QmlXmlListModel
%{_libdir}/cmake/Qt6QmlXmlListModelPrivate
%{_libdir}/cmake/Qt6QmltcPrivate
%{qt6dir}/metatypes/qt6labsanimation_metatypes.json
%{qt6dir}/metatypes/qt6labsfolderlistmodel_metatypes.json
%{qt6dir}/metatypes/qt6labsplatform_metatypes.json
%{qt6dir}/metatypes/qt6labsqmlmodels_metatypes.json
%{qt6dir}/metatypes/qt6labssettings_metatypes.json
%{qt6dir}/metatypes/qt6labssynchronizer_metatypes.json
%{qt6dir}/metatypes/qt6packetprotocolprivate_metatypes.json
%{qt6dir}/metatypes/qt6qml_metatypes.json
%{qt6dir}/metatypes/qt6qmlcompiler_metatypes.json
%{qt6dir}/metatypes/qt6qmlcore_metatypes.json
%{qt6dir}/metatypes/qt6qmldebugprivate_metatypes.json
%{qt6dir}/metatypes/qt6qmldomprivate_metatypes.json
%{qt6dir}/metatypes/qt6qmlformatprivate_metatypes.json
%{qt6dir}/metatypes/qt6qmllocalstorage_metatypes.json
%{qt6dir}/metatypes/qt6qmlmeta_metatypes.json
%{qt6dir}/metatypes/qt6qmlmodels_metatypes.json
%{qt6dir}/metatypes/qt6qmlnetwork_metatypes.json
%{qt6dir}/metatypes/qt6qmltcprivate_metatypes.json
%{qt6dir}/metatypes/qt6qmltoolingsettingsprivate_metatypes.json
%{qt6dir}/metatypes/qt6qmltyperegistrarprivate_metatypes.json
%{qt6dir}/metatypes/qt6qmlworkerscript_metatypes.json
%{qt6dir}/metatypes/qt6qmlxmllistmodel_metatypes.json
%{qt6dir}/mkspecs/features/qmlcache.prf
%{qt6dir}/mkspecs/features/qmltypes.prf
%{qt6dir}/mkspecs/modules/qt_lib_labsanimation.pri
%{qt6dir}/mkspecs/modules/qt_lib_labsanimation_private.pri
%{qt6dir}/mkspecs/modules/qt_lib_labsfolderlistmodel.pri
%{qt6dir}/mkspecs/modules/qt_lib_labsfolderlistmodel_private.pri
%{qt6dir}/mkspecs/modules/qt_lib_labsplatform.pri
%{qt6dir}/mkspecs/modules/qt_lib_labsplatform_private.pri
%{qt6dir}/mkspecs/modules/qt_lib_labsqmlmodels.pri
%{qt6dir}/mkspecs/modules/qt_lib_labsqmlmodels_private.pri
%{qt6dir}/mkspecs/modules/qt_lib_labssettings.pri
%{qt6dir}/mkspecs/modules/qt_lib_labssettings_private.pri
%{qt6dir}/mkspecs/modules/qt_lib_labssynchronizer.pri
%{qt6dir}/mkspecs/modules/qt_lib_labssynchronizer_private.pri
%{qt6dir}/mkspecs/modules/qt_lib_packetprotocol_private.pri
%{qt6dir}/mkspecs/modules/qt_lib_qmlcompiler.pri
%{qt6dir}/mkspecs/modules/qt_lib_qmlcompiler_private.pri
%{qt6dir}/mkspecs/modules/qt_lib_qmlcore.pri
%{qt6dir}/mkspecs/modules/qt_lib_qmlcore_private.pri
%{qt6dir}/mkspecs/modules/qt_lib_qmldebug_private.pri
%{qt6dir}/mkspecs/modules/qt_lib_qmldom_private.pri
%{qt6dir}/mkspecs/modules/qt_lib_qmlformat_private.pri
%{qt6dir}/mkspecs/modules/qt_lib_qmlintegration.pri
%{qt6dir}/mkspecs/modules/qt_lib_qmllocalstorage.pri
%{qt6dir}/mkspecs/modules/qt_lib_qmllocalstorage_private.pri
%{qt6dir}/mkspecs/modules/qt_lib_qmlmeta.pri
%{qt6dir}/mkspecs/modules/qt_lib_qmlmeta_private.pri
%{qt6dir}/mkspecs/modules/qt_lib_qmlmodels.pri
%{qt6dir}/mkspecs/modules/qt_lib_qmlmodels_private.pri
%{qt6dir}/mkspecs/modules/qt_lib_qmlnetwork.pri
%{qt6dir}/mkspecs/modules/qt_lib_qmlnetwork_private.pri
%{qt6dir}/mkspecs/modules/qt_lib_qml.pri
%{qt6dir}/mkspecs/modules/qt_lib_qml_private.pri
%{qt6dir}/mkspecs/modules/qt_lib_qmltc_private.pri
%{qt6dir}/mkspecs/modules/qt_lib_qmltoolingsettings_private.pri
%{qt6dir}/mkspecs/modules/qt_lib_qmltyperegistrar_private.pri
%{qt6dir}/mkspecs/modules/qt_lib_qmlworkerscript.pri
%{qt6dir}/mkspecs/modules/qt_lib_qmlworkerscript_private.pri
%{qt6dir}/mkspecs/modules/qt_lib_qmlxmllistmodel.pri
%{qt6dir}/mkspecs/modules/qt_lib_qmlxmllistmodel_private.pri
%{qt6dir}/modules/LabsAnimation.json
%{qt6dir}/modules/LabsFolderListModel.json
%{qt6dir}/modules/LabsPlatform.json
%{qt6dir}/modules/LabsQmlModels.json
%{qt6dir}/modules/LabsSettings.json
%{qt6dir}/modules/LabsSynchronizer.json
%{qt6dir}/modules/PacketProtocolPrivate.json
%{qt6dir}/modules/Qml.json
%{qt6dir}/modules/QmlCompiler.json
%{qt6dir}/modules/QmlCore.json
%{qt6dir}/modules/QmlDebugPrivate.json
%{qt6dir}/modules/QmlDomPrivate.json
%{qt6dir}/modules/QmlFormatPrivate.json
%{qt6dir}/modules/QmlIntegration.json
%{qt6dir}/modules/QmlLocalStorage.json
%{qt6dir}/modules/QmlMeta.json
%{qt6dir}/modules/QmlModels.json
%{qt6dir}/modules/QmlNetwork.json
%{qt6dir}/modules/QmlToolingSettingsPrivate.json
%{qt6dir}/modules/QmlTypeRegistrarPrivate.json
%{qt6dir}/modules/QmlWorkerScript.json
%{qt6dir}/modules/QmlXmlListModel.json
%{qt6dir}/modules/QmltcPrivate.json

%if %{with doc}
%files -n Qt6Qml-doc
%defattr(644,root,root,755)
%{_docdir}/qt6-doc/qtlabsplatform
%{_docdir}/qt6-doc/qtplatformintegration
%{_docdir}/qt6-doc/qtqml
%{_docdir}/qt6-doc/qtqmlcore
%{_docdir}/qt6-doc/qtqmlmodels
%{_docdir}/qt6-doc/qtqmltest
%{_docdir}/qt6-doc/qtqmlworkerscript
%{_docdir}/qt6-doc/qtqmlxmllistmodel

%files -n Qt6Qml-doc-qch
%defattr(644,root,root,755)
%{_docdir}/qt6-doc/qtlabsplatform.qch
%{_docdir}/qt6-doc/qtplatformintegration.qch
%{_docdir}/qt6-doc/qtqmlcore.qch
%{_docdir}/qt6-doc/qtqmlmodels.qch
%{_docdir}/qt6-doc/qtqml.qch
%{_docdir}/qt6-doc/qtqmltest.qch
%{_docdir}/qt6-doc/qtqmlworkerscript.qch
%{_docdir}/qt6-doc/qtqmlxmllistmodel.qch
%endif

%files -n Qt6Quick
%defattr(644,root,root,755)
%{_libdir}/libQt6LabsSharedImage.so.*.*.*
%ghost %{_libdir}/libQt6LabsSharedImage.so.6
%{_libdir}/libQt6LabsStyleKit.so.*.*.*
%ghost %{_libdir}/libQt6LabsStyleKit.so.6
%{_libdir}/libQt6LabsStyleKitImpl.so.*.*.*
%ghost %{_libdir}/libQt6LabsStyleKitImpl.so.6
%{_libdir}/libQt6LabsWavefrontMesh.so.*.*.*
%ghost %{_libdir}/libQt6LabsWavefrontMesh.so.6
%{_libdir}/libQt6Quick.so.*.*.*
%ghost %{_libdir}/libQt6Quick.so.6
%{_libdir}/libQt6QuickEffects.so.*.*.*
%ghost %{_libdir}/libQt6QuickEffects.so.6
%{_libdir}/libQt6QuickParticles.so.*.*.*
%ghost %{_libdir}/libQt6QuickParticles.so.6
%{_libdir}/libQt6QuickShapes.so.*.*.*
%ghost %{_libdir}/libQt6QuickShapes.so.6
%{_libdir}/libQt6QuickShapesDesignHelpers.so.*.*.*
%ghost %{_libdir}/libQt6QuickShapesDesignHelpers.so.6
%{_libdir}/libQt6QuickVectorImage.so.*.*.*
%ghost %{_libdir}/libQt6QuickVectorImage.so.6
%{_libdir}/libQt6QuickVectorImageGenerator.so.*.*.*
%ghost %{_libdir}/libQt6QuickVectorImageGenerator.so.6
%{_libdir}/libQt6QuickVectorImageHelpers.so.*.*.*
%ghost %{_libdir}/libQt6QuickVectorImageHelpers.so.6
%{_libdir}/libQt6QuickWidgets.so.*.*.*
%ghost %{_libdir}/libQt6QuickWidgets.so.6
%{_libdir}/libQt6QuickControls2.so.*.*.*
%ghost %{_libdir}/libQt6QuickControls2.so.6
%{_libdir}/libQt6QuickControls2Basic.so.*.*.*
%ghost %{_libdir}/libQt6QuickControls2Basic.so.6
%{_libdir}/libQt6QuickControls2BasicStyleImpl.so.*.*.*
%ghost %{_libdir}/libQt6QuickControls2BasicStyleImpl.so.6
%{_libdir}/libQt6QuickControls2FluentWinUI3StyleImpl.so.*.*.*
%ghost %{_libdir}/libQt6QuickControls2FluentWinUI3StyleImpl.so.6
%{_libdir}/libQt6QuickControls2Fusion.so.*.*.*
%ghost %{_libdir}/libQt6QuickControls2Fusion.so.6
%{_libdir}/libQt6QuickControls2FusionStyleImpl.so.*.*.*
%ghost %{_libdir}/libQt6QuickControls2FusionStyleImpl.so.6
%{_libdir}/libQt6QuickControls2Imagine.so.*.*.*
%ghost %{_libdir}/libQt6QuickControls2Imagine.so.6
%{_libdir}/libQt6QuickControls2ImagineStyleImpl.so.*.*.*
%ghost %{_libdir}/libQt6QuickControls2ImagineStyleImpl.so.6
%{_libdir}/libQt6QuickControls2Impl.so.*.*.*
%ghost %{_libdir}/libQt6QuickControls2Impl.so.6
%{_libdir}/libQt6QuickControls2Material.so.*.*.*
%ghost %{_libdir}/libQt6QuickControls2Material.so.6
%{_libdir}/libQt6QuickControls2MaterialStyleImpl.so.*.*.*
%ghost %{_libdir}/libQt6QuickControls2MaterialStyleImpl.so.6
%{_libdir}/libQt6QuickControls2Universal.so.*.*.*
%ghost %{_libdir}/libQt6QuickControls2Universal.so.6
%{_libdir}/libQt6QuickControls2UniversalStyleImpl.so.*.*.*
%ghost %{_libdir}/libQt6QuickControls2UniversalStyleImpl.so.6
%{_libdir}/libQt6QuickDialogs2.so.*.*.*
%ghost %{_libdir}/libQt6QuickDialogs2.so.6
%{_libdir}/libQt6QuickDialogs2QuickImpl.so.*.*.*
%ghost %{_libdir}/libQt6QuickDialogs2QuickImpl.so.6
%{_libdir}/libQt6QuickDialogs2Utils.so.*.*.*
%ghost %{_libdir}/libQt6QuickDialogs2Utils.so.6
%{_libdir}/libQt6QuickLayouts.so.*.*.*
%ghost %{_libdir}/libQt6QuickLayouts.so.6
%{_libdir}/libQt6QuickTemplates2.so.*.*.*
%ghost %{_libdir}/libQt6QuickTemplates2.so.6

%{qt6dir}/plugins/qmltooling/libqmldbg_inspector.so
%{qt6dir}/plugins/qmltooling/libqmldbg_preview.so
%{qt6dir}/plugins/qmltooling/libqmldbg_quickprofiler.so

%if %{with openvg}
%dir %{qt6dir}/plugins/scenegraph
%{qt6dir}/plugins/scenegraph/libqsgopenvgbackend.so
%endif

%dir %{qt6dir}/qml/Qt/labs/sharedimage
%{qt6dir}/qml/Qt/labs/sharedimage/libsharedimageplugin.so
%{qt6dir}/qml/Qt/labs/sharedimage/plugins.qmltypes
%{qt6dir}/qml/Qt/labs/sharedimage/qmldir

%dir %{qt6dir}/qml/Qt/labs/StyleKit
%{qt6dir}/qml/Qt/labs/StyleKit/liblabsstylekitplugin.so
%{qt6dir}/qml/Qt/labs/StyleKit/*.qml
%{qt6dir}/qml/Qt/labs/StyleKit/plugins.qmltypes
%{qt6dir}/qml/Qt/labs/StyleKit/qmldir
%dir %{qt6dir}/qml/Qt/labs/StyleKit/impl
%{qt6dir}/qml/Qt/labs/StyleKit/impl/liblabsstylekitimplplugin.so
%{qt6dir}/qml/Qt/labs/StyleKit/impl/*.qml
%{qt6dir}/qml/Qt/labs/StyleKit/impl/plugins.qmltypes
%{qt6dir}/qml/Qt/labs/StyleKit/impl/qmldir

%dir %{qt6dir}/qml/Qt/labs/wavefrontmesh
%{qt6dir}/qml/Qt/labs/wavefrontmesh/libqmlwavefrontmeshplugin.so
%{qt6dir}/qml/Qt/labs/wavefrontmesh/plugins.qmltypes
%{qt6dir}/qml/Qt/labs/wavefrontmesh/qmldir

%dir %{qt6dir}/qml/QtQuick

%dir %{qt6dir}/qml/QtQuick/Controls
%{qt6dir}/qml/QtQuick/Controls/libqtquickcontrols2plugin.so
%{qt6dir}/qml/QtQuick/Controls/plugins.qmltypes
%{qt6dir}/qml/QtQuick/Controls/qmldir

%dir %{qt6dir}/qml/QtQuick/Controls/Basic
%{qt6dir}/qml/QtQuick/Controls/Basic/*.qml
%{qt6dir}/qml/QtQuick/Controls/Basic/plugins.qmltypes
%{qt6dir}/qml/QtQuick/Controls/Basic/qmldir
%{qt6dir}/qml/QtQuick/Controls/Basic/libqtquickcontrols2basicstyleplugin.so
%dir %{qt6dir}/qml/QtQuick/Controls/Basic/impl
%{qt6dir}/qml/QtQuick/Controls/Basic/impl/libqtquickcontrols2basicstyleimplplugin.so
%{qt6dir}/qml/QtQuick/Controls/Basic/impl/*.qml
%{qt6dir}/qml/QtQuick/Controls/Basic/impl/plugins.qmltypes
%{qt6dir}/qml/QtQuick/Controls/Basic/impl/qmldir

%dir %{qt6dir}/qml/QtQuick/Controls/FluentWinUI3
%{qt6dir}/qml/QtQuick/Controls/FluentWinUI3/*.qml
%{qt6dir}/qml/QtQuick/Controls/FluentWinUI3/plugins.qmltypes
%{qt6dir}/qml/QtQuick/Controls/FluentWinUI3/qmldir
%{qt6dir}/qml/QtQuick/Controls/FluentWinUI3/libqtquickcontrols2fluentwinui3styleplugin.so
%dir %{qt6dir}/qml/QtQuick/Controls/FluentWinUI3/dark
%{qt6dir}/qml/QtQuick/Controls/FluentWinUI3/dark/images
%{qt6dir}/qml/QtQuick/Controls/FluentWinUI3/icons
%dir %{qt6dir}/qml/QtQuick/Controls/FluentWinUI3/impl
%{qt6dir}/qml/QtQuick/Controls/FluentWinUI3/impl/*.qml
%{qt6dir}/qml/QtQuick/Controls/FluentWinUI3/impl/plugins.qmltypes
%{qt6dir}/qml/QtQuick/Controls/FluentWinUI3/impl/qmldir
%{qt6dir}/qml/QtQuick/Controls/FluentWinUI3/impl/libqtquickcontrols2fluentwinui3styleimplplugin.so
%dir %{qt6dir}/qml/QtQuick/Controls/FluentWinUI3/light
%{qt6dir}/qml/QtQuick/Controls/FluentWinUI3/light/images

%dir %{qt6dir}/qml/QtQuick/Controls/Fusion
%{qt6dir}/qml/QtQuick/Controls/Fusion/*.qml
%{qt6dir}/qml/QtQuick/Controls/Fusion/plugins.qmltypes
%{qt6dir}/qml/QtQuick/Controls/Fusion/qmldir
%{qt6dir}/qml/QtQuick/Controls/Fusion/libqtquickcontrols2fusionstyleplugin.so
%dir %{qt6dir}/qml/QtQuick/Controls/Fusion/impl
%{qt6dir}/qml/QtQuick/Controls/Fusion/impl/libqtquickcontrols2fusionstyleimplplugin.so
%{qt6dir}/qml/QtQuick/Controls/Fusion/impl/*.qml
%{qt6dir}/qml/QtQuick/Controls/Fusion/impl/plugins.qmltypes
%{qt6dir}/qml/QtQuick/Controls/Fusion/impl/qmldir
%dir %{qt6dir}/qml/QtQuick/Controls/Imagine
%{qt6dir}/qml/QtQuick/Controls/Imagine/*.qml
%{qt6dir}/qml/QtQuick/Controls/Imagine/plugins.qmltypes
%{qt6dir}/qml/QtQuick/Controls/Imagine/qmldir
%{qt6dir}/qml/QtQuick/Controls/Imagine/libqtquickcontrols2imaginestyleplugin.so
%dir %{qt6dir}/qml/QtQuick/Controls/Imagine/impl
%{qt6dir}/qml/QtQuick/Controls/Imagine/impl/libqtquickcontrols2imaginestyleimplplugin.so
%{qt6dir}/qml/QtQuick/Controls/Imagine/impl/*.qml
%{qt6dir}/qml/QtQuick/Controls/Imagine/impl/QuickControls2ImagineStyleImpl.qmltypes
%{qt6dir}/qml/QtQuick/Controls/Imagine/impl/qmldir
%dir %{qt6dir}/qml/QtQuick/Controls/Material
%{qt6dir}/qml/QtQuick/Controls/Material/*.qml
%{qt6dir}/qml/QtQuick/Controls/Material/plugins.qmltypes
%{qt6dir}/qml/QtQuick/Controls/Material/qmldir
%{qt6dir}/qml/QtQuick/Controls/Material/libqtquickcontrols2materialstyleplugin.so
%dir %{qt6dir}/qml/QtQuick/Controls/Material/impl
%{qt6dir}/qml/QtQuick/Controls/Material/impl/libqtquickcontrols2materialstyleimplplugin.so
%{qt6dir}/qml/QtQuick/Controls/Material/impl/*.qml
%{qt6dir}/qml/QtQuick/Controls/Material/impl/plugins.qmltypes
%{qt6dir}/qml/QtQuick/Controls/Material/impl/qmldir
%dir %{qt6dir}/qml/QtQuick/Controls/Universal
%{qt6dir}/qml/QtQuick/Controls/Universal/*.qml
%{qt6dir}/qml/QtQuick/Controls/Universal/plugins.qmltypes
%{qt6dir}/qml/QtQuick/Controls/Universal/qmldir
%{qt6dir}/qml/QtQuick/Controls/Universal/libqtquickcontrols2universalstyleplugin.so
%dir %{qt6dir}/qml/QtQuick/Controls/Universal/impl
%{qt6dir}/qml/QtQuick/Controls/Universal/impl/libqtquickcontrols2universalstyleimplplugin.so
%{qt6dir}/qml/QtQuick/Controls/Universal/impl/*.qml
%{qt6dir}/qml/QtQuick/Controls/Universal/impl/plugins.qmltypes
%{qt6dir}/qml/QtQuick/Controls/Universal/impl/qmldir
%dir %{qt6dir}/qml/QtQuick/Controls/designer
%{qt6dir}/qml/QtQuick/Controls/designer/images
%{qt6dir}/qml/QtQuick/Controls/designer/*.qml
%{qt6dir}/qml/QtQuick/Controls/designer/qtquickcontrols2.metainfo

%dir %{qt6dir}/qml/QtQuick/Controls/impl
%{qt6dir}/qml/QtQuick/Controls/impl/libqtquickcontrols2implplugin.so
%{qt6dir}/qml/QtQuick/Controls/impl/*.qml
%{qt6dir}/qml/QtQuick/Controls/impl/plugins.qmltypes
%{qt6dir}/qml/QtQuick/Controls/impl/qmldir

%dir %{qt6dir}/qml/QtQuick/Dialogs
%{qt6dir}/qml/QtQuick/Dialogs/libqtquickdialogsplugin.so
%{qt6dir}/qml/QtQuick/Dialogs/plugins.qmltypes
%{qt6dir}/qml/QtQuick/Dialogs/qmldir
%dir %{qt6dir}/qml/QtQuick/Dialogs/quickimpl
%{qt6dir}/qml/QtQuick/Dialogs/quickimpl/libqtquickdialogs2quickimplplugin.so
%{qt6dir}/qml/QtQuick/Dialogs/quickimpl/plugins.qmltypes
%{qt6dir}/qml/QtQuick/Dialogs/quickimpl/qml
%{qt6dir}/qml/QtQuick/Dialogs/quickimpl/qmldir

%dir %{qt6dir}/qml/QtQuick/Effects
%{qt6dir}/qml/QtQuick/Effects/libeffectsplugin.so
%{qt6dir}/qml/QtQuick/Effects/plugins.qmltypes
%{qt6dir}/qml/QtQuick/Effects/qmldir

%dir %{qt6dir}/qml/QtQuick/Layouts
%{qt6dir}/qml/QtQuick/Layouts/libqquicklayoutsplugin.so
%{qt6dir}/qml/QtQuick/Layouts/plugins.qmltypes
%{qt6dir}/qml/QtQuick/Layouts/qmldir

%dir %{qt6dir}/qml/QtQuick/LocalStorage
%{qt6dir}/qml/QtQuick/LocalStorage/libqmllocalstorageplugin.so
%{qt6dir}/qml/QtQuick/LocalStorage/plugins.qmltypes
%{qt6dir}/qml/QtQuick/LocalStorage/qmldir

%dir %{qt6dir}/qml/QtQuick/Particles
%{qt6dir}/qml/QtQuick/Particles/libparticlesplugin.so
%{qt6dir}/qml/QtQuick/Particles/plugins.qmltypes
%{qt6dir}/qml/QtQuick/Particles/qmldir

%dir %{qt6dir}/qml/QtQuick/Shapes
%{qt6dir}/qml/QtQuick/Shapes/libqmlshapesplugin.so
%{qt6dir}/qml/QtQuick/Shapes/plugins.qmltypes
%{qt6dir}/qml/QtQuick/Shapes/qmldir

%dir %{qt6dir}/qml/QtQuick/Shapes/DesignHelpers
%{qt6dir}/qml/QtQuick/Shapes/DesignHelpers/libqtquickshapesdesignhelpersplugin.so
%{qt6dir}/qml/QtQuick/Shapes/DesignHelpers/plugins.qmltypes
%{qt6dir}/qml/QtQuick/Shapes/DesignHelpers/qmldir

%dir %{qt6dir}/qml/QtQuick/Templates
%{qt6dir}/qml/QtQuick/Templates/libqtquicktemplates2plugin.so
%{qt6dir}/qml/QtQuick/Templates/plugins.qmltypes
%{qt6dir}/qml/QtQuick/Templates/qmldir

%dir %{qt6dir}/qml/QtQuick/VectorImage
%{qt6dir}/qml/QtQuick/VectorImage/libqquickvectorimageplugin.so
%{qt6dir}/qml/QtQuick/VectorImage/plugins.qmltypes
%{qt6dir}/qml/QtQuick/VectorImage/qmldir

%dir %{qt6dir}/qml/QtQuick/VectorImage/Helpers
%{qt6dir}/qml/QtQuick/VectorImage/Helpers/libqquickvectorimagehelpersplugin.so
%{qt6dir}/qml/QtQuick/VectorImage/Helpers/plugins.qmltypes
%{qt6dir}/qml/QtQuick/VectorImage/Helpers/qmldir

%dir %{qt6dir}/qml/QtQuick/Window
%{qt6dir}/qml/QtQuick/Window/libquickwindowplugin.so
%{qt6dir}/qml/QtQuick/Window/quickwindow.qmltypes
%{qt6dir}/qml/QtQuick/Window/qmldir

%{qt6dir}/qml/QtQuick/libqtquick2plugin.so
%{qt6dir}/qml/QtQuick/plugins.qmltypes
%{qt6dir}/qml/QtQuick/qmldir

%dir %{qt6dir}/qml/QtQuick/tooling
%{qt6dir}/qml/QtQuick/tooling/libquicktoolingplugin.so
%{qt6dir}/qml/QtQuick/tooling/quicktooling.qmltypes
%{qt6dir}/qml/QtQuick/tooling/qmldir
%{qt6dir}/qml/QtQuick/tooling/*.qml

%files -n Qt6Quick-devel
%defattr(644,root,root,755)
%attr(755,root,root) %{qt6dir}/bin/qmldom
%attr(755,root,root) %{qt6dir}/bin/qmltc
%{_libdir}/libQt6LabsSharedImage.so
%{_libdir}/libQt6LabsStyleKit.so
%{_libdir}/libQt6LabsStyleKitImpl.so
%{_libdir}/libQt6LabsWavefrontMesh.so
%{_libdir}/libQt6Quick.so
%{_libdir}/libQt6QuickEffects.so
%{_libdir}/libQt6QuickControls2.so
%{_libdir}/libQt6QuickControls2Basic.so
%{_libdir}/libQt6QuickControls2BasicStyleImpl.so
%{_libdir}/libQt6QuickControls2FluentWinUI3StyleImpl.so
%{_libdir}/libQt6QuickControls2Fusion.so
%{_libdir}/libQt6QuickControls2FusionStyleImpl.so
%{_libdir}/libQt6QuickControls2Imagine.so
%{_libdir}/libQt6QuickControls2ImagineStyleImpl.so
%{_libdir}/libQt6QuickControls2Impl.so
%{_libdir}/libQt6QuickControls2Material.so
%{_libdir}/libQt6QuickControls2MaterialStyleImpl.so
%{_libdir}/libQt6QuickControls2Universal.so
%{_libdir}/libQt6QuickControls2UniversalStyleImpl.so
%{_libdir}/libQt6QuickDialogs2QuickImpl.so
%{_libdir}/libQt6QuickDialogs2.so
%{_libdir}/libQt6QuickDialogs2Utils.so
%{_libdir}/libQt6QuickLayouts.so
%{_libdir}/libQt6QuickParticles.so
%{_libdir}/libQt6QuickShapes.so
%{_libdir}/libQt6QuickShapesDesignHelpers.so
%{_libdir}/libQt6QuickTemplates2.so
%{_libdir}/libQt6QuickVectorImage.so
%{_libdir}/libQt6QuickVectorImageGenerator.so
%{_libdir}/libQt6QuickVectorImageHelpers.so
%{_libdir}/libQt6QuickWidgets.so
%{_libdir}/libQt6LabsSharedImage.prl
%{_libdir}/libQt6LabsStyleKit.prl
%{_libdir}/libQt6LabsStyleKitImpl.prl
%{_libdir}/libQt6LabsWavefrontMesh.prl
%{_libdir}/libQt6Quick.prl
%{_libdir}/libQt6QuickControls2.prl
%{_libdir}/libQt6QuickControls2Basic.prl
%{_libdir}/libQt6QuickControls2BasicStyleImpl.prl
%{_libdir}/libQt6QuickControls2FluentWinUI3StyleImpl.prl
%{_libdir}/libQt6QuickControls2Fusion.prl
%{_libdir}/libQt6QuickControls2FusionStyleImpl.prl
%{_libdir}/libQt6QuickControls2Imagine.prl
%{_libdir}/libQt6QuickControls2ImagineStyleImpl.prl
%{_libdir}/libQt6QuickControls2Impl.prl
%{_libdir}/libQt6QuickControls2Material.prl
%{_libdir}/libQt6QuickControls2MaterialStyleImpl.prl
%{_libdir}/libQt6QuickControls2Universal.prl
%{_libdir}/libQt6QuickControls2UniversalStyleImpl.prl
%{_libdir}/libQt6QuickDialogs2.prl
%{_libdir}/libQt6QuickDialogs2QuickImpl.prl
%{_libdir}/libQt6QuickDialogs2Utils.prl
%{_libdir}/libQt6QuickEffects.prl
%{_libdir}/libQt6QuickLayouts.prl
%{_libdir}/libQt6QuickParticles.prl
%{_libdir}/libQt6QuickShapes.prl
%{_libdir}/libQt6QuickShapesDesignHelpers.prl
%{_libdir}/libQt6QuickTemplates2.prl
%{_libdir}/libQt6QuickVectorImage.prl
%{_libdir}/libQt6QuickVectorImageGenerator.prl
%{_libdir}/libQt6QuickVectorImageHelpers.prl
%{_libdir}/libQt6QuickWidgets.prl
%{qt6dir}/metatypes/qt6quick_metatypes.json
%{qt6dir}/metatypes/qt6quickshapes_metatypes.json
%{_includedir}/qt6/QtLabsSharedImage
%{_includedir}/qt6/QtLabsStyleKit
%{_includedir}/qt6/QtLabsStyleKitImpl
%{_includedir}/qt6/QtLabsWavefrontMesh
%{_includedir}/qt6/QtQuick
%{_includedir}/qt6/QtQuickControls2
%{_includedir}/qt6/QtQuickControls2Basic
%{_includedir}/qt6/QtQuickControls2BasicStyleImpl
%{_includedir}/qt6/QtQuickControls2FluentWinUI3StyleImpl
%{_includedir}/qt6/QtQuickControls2Fusion
%{_includedir}/qt6/QtQuickControls2FusionStyleImpl
%{_includedir}/qt6/QtQuickControls2Imagine
%{_includedir}/qt6/QtQuickControls2ImagineStyleImpl
%{_includedir}/qt6/QtQuickControls2Impl
%{_includedir}/qt6/QtQuickControls2Material
%{_includedir}/qt6/QtQuickControls2MaterialStyleImpl
%{_includedir}/qt6/QtQuickControls2Universal
%{_includedir}/qt6/QtQuickControls2UniversalStyleImpl
%{_includedir}/qt6/QtQuickDialogs2
%{_includedir}/qt6/QtQuickDialogs2QuickImpl
%{_includedir}/qt6/QtQuickDialogs2Utils
%{_includedir}/qt6/QtQuickEffects
%{_includedir}/qt6/QtQuickLayouts
%{_includedir}/qt6/QtQuickParticles
%{_includedir}/qt6/QtQuickShapes
%{_includedir}/qt6/QtQuickShapesDesignHelpers
%{_includedir}/qt6/QtQuickTemplates2
%{_includedir}/qt6/QtQuickVectorImage
%{_includedir}/qt6/QtQuickVectorImageGenerator
%{_includedir}/qt6/QtQuickVectorImageHelpers
%{_includedir}/qt6/QtQuickWidgets
%{_pkgconfigdir}/Qt6LabsSharedImage.pc
%{_pkgconfigdir}/Qt6LabsStyleKit.pc
%{_pkgconfigdir}/Qt6LabsStyleKitImpl.pc
%{_pkgconfigdir}/Qt6LabsWavefrontMesh.pc
%{_pkgconfigdir}/Qt6Quick.pc
%{_pkgconfigdir}/Qt6QuickWidgets.pc
%{_pkgconfigdir}/Qt6QuickControls2.pc
%{_pkgconfigdir}/Qt6QuickControls2Basic.pc
%{_pkgconfigdir}/Qt6QuickControls2BasicStyleImpl.pc
%{_pkgconfigdir}/Qt6QuickControls2FluentWinUI3StyleImpl.pc
%{_pkgconfigdir}/Qt6QuickControls2Fusion.pc
%{_pkgconfigdir}/Qt6QuickControls2FusionStyleImpl.pc
%{_pkgconfigdir}/Qt6QuickControls2Imagine.pc
%{_pkgconfigdir}/Qt6QuickControls2ImagineStyleImpl.pc
%{_pkgconfigdir}/Qt6QuickControls2Impl.pc
%{_pkgconfigdir}/Qt6QuickControls2Material.pc
%{_pkgconfigdir}/Qt6QuickControls2MaterialStyleImpl.pc
%{_pkgconfigdir}/Qt6QuickControls2Universal.pc
%{_pkgconfigdir}/Qt6QuickControls2UniversalStyleImpl.pc
%{_pkgconfigdir}/Qt6QuickDialogs2.pc
%{_pkgconfigdir}/Qt6QuickDialogs2QuickImpl.pc
%{_pkgconfigdir}/Qt6QuickDialogs2Utils.pc
%{_pkgconfigdir}/Qt6QuickEffects.pc
%{_pkgconfigdir}/Qt6QuickLayouts.pc
%{_pkgconfigdir}/Qt6QuickShapes.pc
%{_pkgconfigdir}/Qt6QuickTemplates2.pc
%{_pkgconfigdir}/Qt6QuickVectorImage.pc
%{_pkgconfigdir}/Qt6QuickVectorImageHelpers.pc
%{_libdir}/cmake/Qt6LabsSharedImage
%{_libdir}/cmake/Qt6LabsSharedImagePrivate
%{_libdir}/cmake/Qt6LabsStyleKit
%{_libdir}/cmake/Qt6LabsStyleKitImpl
%{_libdir}/cmake/Qt6LabsStyleKitImplPrivate
%{_libdir}/cmake/Qt6LabsStyleKitPrivate
%{_libdir}/cmake/Qt6LabsWavefrontMesh
%{_libdir}/cmake/Qt6LabsWavefrontMeshPrivate
%{_libdir}/cmake/Qt6Quick
%{_libdir}/cmake/Qt6QuickPrivate
%{_libdir}/cmake/Qt6QuickControls2
%{_libdir}/cmake/Qt6QuickControls2Private
%{_libdir}/cmake/Qt6QuickControls2Basic
%{_libdir}/cmake/Qt6QuickControls2BasicPrivate
%{_libdir}/cmake/Qt6QuickControls2BasicStyleImpl
%{_libdir}/cmake/Qt6QuickControls2BasicStyleImplPrivate
%{_libdir}/cmake/Qt6QuickControls2FluentWinUI3StyleImpl
%{_libdir}/cmake/Qt6QuickControls2FluentWinUI3StyleImplPrivate
%{_libdir}/cmake/Qt6QuickControls2Fusion
%{_libdir}/cmake/Qt6QuickControls2FusionPrivate
%{_libdir}/cmake/Qt6QuickControls2FusionStyleImpl
%{_libdir}/cmake/Qt6QuickControls2FusionStyleImplPrivate
%{_libdir}/cmake/Qt6QuickControls2Imagine
%{_libdir}/cmake/Qt6QuickControls2ImaginePrivate
%{_libdir}/cmake/Qt6QuickControls2ImagineStyleImpl
%{_libdir}/cmake/Qt6QuickControls2Impl
%{_libdir}/cmake/Qt6QuickControls2ImplPrivate
%{_libdir}/cmake/Qt6QuickControls2Material
%{_libdir}/cmake/Qt6QuickControls2MaterialPrivate
%{_libdir}/cmake/Qt6QuickControls2MaterialStyleImpl
%{_libdir}/cmake/Qt6QuickControls2MaterialStyleImplPrivate
%{_libdir}/cmake/Qt6QuickControls2Universal
%{_libdir}/cmake/Qt6QuickControls2UniversalPrivate
%{_libdir}/cmake/Qt6QuickControls2UniversalStyleImpl
%{_libdir}/cmake/Qt6QuickControls2UniversalStyleImplPrivate
%{_libdir}/cmake/Qt6QuickDialogs2
%{_libdir}/cmake/Qt6QuickDialogs2Private
%{_libdir}/cmake/Qt6QuickDialogs2QuickImpl
%{_libdir}/cmake/Qt6QuickDialogs2QuickImplPrivate
%{_libdir}/cmake/Qt6QuickDialogs2Utils
%{_libdir}/cmake/Qt6QuickDialogs2UtilsPrivate
%{_libdir}/cmake/Qt6QuickEffects
%{_libdir}/cmake/Qt6QuickEffectsPrivate
%{_libdir}/cmake/Qt6QuickLayouts
%{_libdir}/cmake/Qt6QuickLayoutsPrivate
%{_libdir}/cmake/Qt6QuickParticlesPrivate
%{_libdir}/cmake/Qt6QuickShapes
%{_libdir}/cmake/Qt6QuickShapesDesignHelpersPrivate
%{_libdir}/cmake/Qt6QuickShapesPrivate
%{_libdir}/cmake/Qt6QuickTemplates2
%{_libdir}/cmake/Qt6QuickTemplates2Private
%{_libdir}/cmake/Qt6QuickTools
%{_libdir}/cmake/Qt6QuickVectorImage
%{_libdir}/cmake/Qt6QuickVectorImagePrivate
%{_libdir}/cmake/Qt6QuickVectorImageGeneratorPrivate
%{_libdir}/cmake/Qt6QuickVectorImageHelpers
%{_libdir}/cmake/Qt6QuickVectorImageHelpersPrivate
%{_libdir}/cmake/Qt6QuickWidgets
%{_libdir}/cmake/Qt6QuickWidgetsPrivate
%{qt6dir}/mkspecs/features/qtquickcompiler.prf
%{qt6dir}/mkspecs/modules/qt_lib_labssharedimage.pri
%{qt6dir}/mkspecs/modules/qt_lib_labssharedimage_private.pri
%{qt6dir}/mkspecs/modules/qt_lib_labsstylekit.pri
%{qt6dir}/mkspecs/modules/qt_lib_labsstylekit_private.pri
%{qt6dir}/mkspecs/modules/qt_lib_labsstylekitimpl.pri
%{qt6dir}/mkspecs/modules/qt_lib_labsstylekitimpl_private.pri
%{qt6dir}/mkspecs/modules/qt_lib_labswavefrontmesh.pri
%{qt6dir}/mkspecs/modules/qt_lib_labswavefrontmesh_private.pri
%{qt6dir}/mkspecs/modules/qt_lib_quickcontrols2.pri
%{qt6dir}/mkspecs/modules/qt_lib_quickcontrols2_private.pri
%{qt6dir}/mkspecs/modules/qt_lib_quickcontrols2basic.pri
%{qt6dir}/mkspecs/modules/qt_lib_quickcontrols2basic_private.pri
%{qt6dir}/mkspecs/modules/qt_lib_quickcontrols2basicstyleimpl.pri
%{qt6dir}/mkspecs/modules/qt_lib_quickcontrols2basicstyleimpl_private.pri
%{qt6dir}/mkspecs/modules/qt_lib_quickcontrols2fluentwinui3styleimpl.pri
%{qt6dir}/mkspecs/modules/qt_lib_quickcontrols2fluentwinui3styleimpl_private.pri
%{qt6dir}/mkspecs/modules/qt_lib_quickcontrols2fusion.pri
%{qt6dir}/mkspecs/modules/qt_lib_quickcontrols2fusion_private.pri
%{qt6dir}/mkspecs/modules/qt_lib_quickcontrols2fusionstyleimpl.pri
%{qt6dir}/mkspecs/modules/qt_lib_quickcontrols2fusionstyleimpl_private.pri
%{qt6dir}/mkspecs/modules/qt_lib_quickcontrols2imagine.pri
%{qt6dir}/mkspecs/modules/qt_lib_quickcontrols2imagine_private.pri
%{qt6dir}/mkspecs/modules/qt_lib_quickcontrols2imaginestyleimpl.pri
%{qt6dir}/mkspecs/modules/qt_lib_quickcontrols2impl.pri
%{qt6dir}/mkspecs/modules/qt_lib_quickcontrols2impl_private.pri
%{qt6dir}/mkspecs/modules/qt_lib_quickcontrols2material.pri
%{qt6dir}/mkspecs/modules/qt_lib_quickcontrols2material_private.pri
%{qt6dir}/mkspecs/modules/qt_lib_quickcontrols2materialstyleimpl.pri
%{qt6dir}/mkspecs/modules/qt_lib_quickcontrols2materialstyleimpl_private.pri
%{qt6dir}/mkspecs/modules/qt_lib_quickcontrols2universal.pri
%{qt6dir}/mkspecs/modules/qt_lib_quickcontrols2universal_private.pri
%{qt6dir}/mkspecs/modules/qt_lib_quickcontrols2universalstyleimpl.pri
%{qt6dir}/mkspecs/modules/qt_lib_quickcontrols2universalstyleimpl_private.pri
%{qt6dir}/mkspecs/modules/qt_lib_quickdialogs2.pri
%{qt6dir}/mkspecs/modules/qt_lib_quickdialogs2_private.pri
%{qt6dir}/mkspecs/modules/qt_lib_quickdialogs2quickimpl.pri
%{qt6dir}/mkspecs/modules/qt_lib_quickdialogs2quickimpl_private.pri
%{qt6dir}/mkspecs/modules/qt_lib_quickdialogs2utils.pri
%{qt6dir}/mkspecs/modules/qt_lib_quickdialogs2utils_private.pri
%{qt6dir}/mkspecs/modules/qt_lib_quickeffects.pri
%{qt6dir}/mkspecs/modules/qt_lib_quickeffects_private.pri
%{qt6dir}/mkspecs/modules/qt_lib_quicklayouts.pri
%{qt6dir}/mkspecs/modules/qt_lib_quicklayouts_private.pri
%{qt6dir}/mkspecs/modules/qt_lib_quickparticles_private.pri
%{qt6dir}/mkspecs/modules/qt_lib_quick.pri
%{qt6dir}/mkspecs/modules/qt_lib_quick_private.pri
%{qt6dir}/mkspecs/modules/qt_lib_quickshapes.pri
%{qt6dir}/mkspecs/modules/qt_lib_quickshapes_private.pri
%{qt6dir}/mkspecs/modules/qt_lib_quickshapesdesignhelpers_private.pri
%{qt6dir}/mkspecs/modules/qt_lib_quicktemplates2.pri
%{qt6dir}/mkspecs/modules/qt_lib_quicktemplates2_private.pri
%{qt6dir}/mkspecs/modules/qt_lib_quickwidgets.pri
%{qt6dir}/mkspecs/modules/qt_lib_quickwidgets_private.pri
%{qt6dir}/mkspecs/modules/qt_lib_quickvectorimage.pri
%{qt6dir}/mkspecs/modules/qt_lib_quickvectorimage_private.pri
%{qt6dir}/mkspecs/modules/qt_lib_quickvectorimagegenerator_private.pri
%{qt6dir}/mkspecs/modules/qt_lib_quickvectorimagehelpers.pri
%{qt6dir}/mkspecs/modules/qt_lib_quickvectorimagehelpers_private.pri
%{qt6dir}/modules/LabsSharedImage.json
%{qt6dir}/modules/LabsStyleKit.json
%{qt6dir}/modules/LabsStyleKitImpl.json
%{qt6dir}/modules/LabsWavefrontMesh.json
%{qt6dir}/modules/Quick.json
%{qt6dir}/modules/QuickControls2.json
%{qt6dir}/modules/QuickControls2Basic.json
%{qt6dir}/modules/QuickControls2BasicStyleImpl.json
%{qt6dir}/modules/QuickControls2FluentWinUI3StyleImpl.json
%{qt6dir}/modules/QuickControls2Fusion.json
%{qt6dir}/modules/QuickControls2FusionStyleImpl.json
%{qt6dir}/modules/QuickControls2Imagine.json
%{qt6dir}/modules/QuickControls2ImagineStyleImpl.json
%{qt6dir}/modules/QuickControls2Impl.json
%{qt6dir}/modules/QuickControls2Material.json
%{qt6dir}/modules/QuickControls2MaterialStyleImpl.json
%{qt6dir}/modules/QuickControls2Universal.json
%{qt6dir}/modules/QuickControls2UniversalStyleImpl.json
%{qt6dir}/modules/QuickDialogs2.json
%{qt6dir}/modules/QuickDialogs2QuickImpl.json
%{qt6dir}/modules/QuickDialogs2Utils.json
%{qt6dir}/modules/QuickEffects.json
%{qt6dir}/modules/QuickLayouts.json
%{qt6dir}/modules/QuickShapes.json
%{qt6dir}/modules/QuickTemplates2.json
%{qt6dir}/modules/QuickWidgets.json
%{qt6dir}/modules/QuickVectorImage.json
%{qt6dir}/modules/QuickVectorImageGeneratorPrivate.json
%{qt6dir}/modules/QuickVectorImageHelpers.json
%{qt6dir}/metatypes/qt6labssharedimage_metatypes.json
%{qt6dir}/metatypes/qt6labsstylekit_metatypes.json
%{qt6dir}/metatypes/qt6labsstylekitimpl_metatypes.json
%{qt6dir}/metatypes/qt6labswavefrontmesh_metatypes.json
%{qt6dir}/metatypes/qt6quickcontrols2_metatypes.json
%{qt6dir}/metatypes/qt6quickcontrols2basic_metatypes.json
%{qt6dir}/metatypes/qt6quickcontrols2basicstyleimpl_metatypes.json
%{qt6dir}/metatypes/qt6quickcontrols2fluentwinui3styleimpl_metatypes.json
%{qt6dir}/metatypes/qt6quickcontrols2fusion_metatypes.json
%{qt6dir}/metatypes/qt6quickcontrols2fusionstyleimpl_metatypes.json
%{qt6dir}/metatypes/qt6quickcontrols2imagine_metatypes.json
%{qt6dir}/metatypes/qt6quickcontrols2imaginestyleimpl_metatypes.json
%{qt6dir}/metatypes/qt6quickcontrols2impl_metatypes.json
%{qt6dir}/metatypes/qt6quickcontrols2material_metatypes.json
%{qt6dir}/metatypes/qt6quickcontrols2materialstyleimpl_metatypes.json
%{qt6dir}/metatypes/qt6quickcontrols2universal_metatypes.json
%{qt6dir}/metatypes/qt6quickcontrols2universalstyleimpl_metatypes.json
%{qt6dir}/metatypes/qt6quickdialogs2_metatypes.json
%{qt6dir}/metatypes/qt6quickdialogs2quickimpl_metatypes.json
%{qt6dir}/metatypes/qt6quickdialogs2utils_metatypes.json
%{qt6dir}/metatypes/qt6quickeffects_metatypes.json
%{qt6dir}/metatypes/qt6quicklayouts_metatypes.json
%{qt6dir}/metatypes/qt6quicktemplates2_metatypes.json
%{qt6dir}/metatypes/qt6quickvectorimage_metatypes.json
%{qt6dir}/metatypes/qt6quickvectorimagegeneratorprivate_metatypes.json
%{qt6dir}/metatypes/qt6quickvectorimagehelpers_metatypes.json
%{qt6dir}/metatypes/qt6quickwidgets_metatypes.json

%if %{with doc}
%files -n Qt6Quick-doc
%defattr(644,root,root,755)
%{_docdir}/qt6-doc/qtlabsstylekit
%{_docdir}/qt6-doc/qtquick
%{_docdir}/qt6-doc/qtquickcontrols
%{_docdir}/qt6-doc/qtquickdialogs

%files -n Qt6Quick-doc-qch
%defattr(644,root,root,755)
%{_docdir}/qt6-doc/qtlabsstylekit.qch
%{_docdir}/qt6-doc/qtquick.qch
%{_docdir}/qt6-doc/qtquickcontrols.qch
%{_docdir}/qt6-doc/qtquickdialogs.qch
%endif
