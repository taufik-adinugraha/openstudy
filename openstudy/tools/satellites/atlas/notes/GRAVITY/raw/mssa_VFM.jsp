


<!doctype html>
<html>

<head>
<meta charset="utf-8">
<title>Macau Science Satellites</title>
<meta name="keywords" content="" />
<meta name="description" content="" />
<meta name="viewport" content="width=device-width, initial-scale=1, maximum-scale=1, user-scalable=no">
<meta name="format-detection" content="telephone=no">
<meta http-equiv="X-UA-Compatible" content="IE=Edge，chrome=1">
<meta name="google-site-verification" content="1N-hdw3Oq7ZUulv_7dzEvC7aoqnPXawrM1iLEThK49o" />
<link rel="icon" type="image/x-icon" href="favicon.ico">
<link rel="stylesheet" type="text/css" href="css/common.css">
<link rel="stylesheet" type="text/css" href="css/swiper.min.css">
<link rel="stylesheet" type="text/css" href="css/style.css">
<link rel="stylesheet" type="text/css" href="css/mobile.css">
<link rel="stylesheet" type="text/css" href="css/animate.min.css">
<script src="js/angular.min.js"></script>
<script src="js/angular.init.js"></script>
</head>

<body ng-app="app" ng-controller="AppCtrl">
	<div id="body_main" class="inside-pages" ng-controller="GnssCtrl">
		<div class="mnav">
			<div class="mheader">
				<ul>
					<a href="index.html" class="mlogo"></a>
					<div class="menu-toggle">
						<a href="#cd-nav" class="cd-nav-trigger">
							<span class="hamburger"></span><span class="cross"></span>
						</a>
					</div>
				</ul>
			</div>
			<nav class="cd-nav-container" id="cd-nav">
				<div class="nav-container">
					<ul class="cd-nav">
						<li><a href="index.html">Home</a></li>
						<li><a href="javascript:;" class="twonav">Mission</a>
							<ul class="mchildren">
								<a href="introduction.html">Introduction</a>
								<a href="objectives.html">MSS Objectives</a>
								<a href="illustration.html">Orbit Illustration</a>
								<a href="collaboration.html">Collaboration</a>
							</ul></li>
						<li><a href="javascript:;" class="twonav">Instruments</a>
							<ul class="mchildren">
								<a href="javascript:;" onclick="shownav(mssa)">MSS-1-A</a>
								<a href="javascript:;" onclick="shownav(mssb)">MSS-1-B</a>
							</ul></li>
						<li><a href="javascript:;" class="twonav">Data</a>
							<ul class="mchildren">
								<a href="data.html">Data Access</a>
								<a href="handbook.html">Product Data Handbook</a>
							</ul></li>
						<li><a href="javascript:;" class="twonav">Science</a>
							<ul class="mchildren">
								<a href="geodynamo.html">Geodynamo</a>
								<a href="modeling.html">Global Modeling</a>
								<a href="lithosphere.html">Lithosphere</a>
								<a href="mantle.html">Mantle</a>
								<a href="ocean.html">Ocean</a>
								<a href="environment.html">Space Environment</a>
								<a href="team.html">Scientific Teams</a>
							</ul></li>
						<li><a href="javascript:;" class="twonav">News</a>
							<ul class="mchildren">
								<a href="books.html">MSS Publications</a>
								<a href="news.html">News</a>
								<a href="meeting.html">Meeting</a>

								<!-- 
								<a href="projects.html">Projects</a>
								<a href="events.html">Events</a>
								 -->
							</ul></li>
					</ul>

					<div class="mlanguage">
						<img src="images/logo_school.svg" alt="" />
					</div>
				</div>
				<div class="shownav-c" id="mssa">
					<a href="javascript:;" onclick="closenav(mssa)" class="closenav">Return</a>
					<ul>
						<li><a href="mssa_CDS.html">CDSM</a> <a href="mssa_FGM.html">FGM</a> <a href="mssa_EPD.html">EPD</a> <a href="mssa_VFM.html">VFM</a> <a href="mssa_ASC.html">ASC</a> <a href="mssa_GNS.html">GNSS</a> <a href="mssa_SLR.html">SLR</a></li>
					</ul>
				</div>
				<div class="shownav-c" id="mssb">
					<a href="javascript:;" onclick="closenav(mssb)" class="closenav">Return</a>
					<ul>
						<li><a href="mssb_EPD.html">EPD</a> <a href="mssb_SXD.html">SXD</a></li>
					</ul>
				</div>
				<div class="shownav-c" id="outputs">
					<a href="javascript:;" onclick="closenav(outputs)" class="closenav">Return</a>
					<ul>
						<li><a href="geodynamo.html">Geodynamo</a> <a href="modeling.html">Global Modeling</a> <a href="lithosphere.html">Lithosphere</a> <a href="mantle.html">Mantle</a> <a href="ocean.html">Ocean</a> <a href="environment.html">Space Environment</a></li>
					</ul>
				</div>
			</nav>
			<div class="cd-overlay"></div>
		</div>

		<div class="header">
			<div class="content">
				<div class="left">
					<a href="index.html" class="logo">
						<img src="images/logo.svg" alt="" />
					</a>
				</div>
				<div class="center">
					<div class="nav">
						<li _t_nav="2"><a href="javascript:;">Mission</a></li>
						<li _t_nav="3"><a href="javascript:;">Instruments</a></li>
						<li _t_nav="4"><a href="javascript:;">Data</a></li>
						<li _t_nav="5"><a href="javascript:;">Science</a></li>
						<li _t_nav="6"><a href="javascript:;">News</a></li>
					</div>
				</div>
				<div class="right">
				
				<a href="https://mista.must.edu.mo" ><img src="images/logo_school.svg" alt="" /></a>
					
				</div>
			</div>
			<div class="header-nav-show">
				<div class="content">
					<div class="nav-content Hide" _t_nav="2" id="2">
						<div class="item-nav">
							<div class="left w50">
								<a href="introduction.html">
									<div class="ntitle">
										<h3>Introduction</h3>
									</div>
									<div class="img">
										<img src="images/introduction.jpg" alt="" />
									</div>
									<div class="text">A new high-precision constellation of the geomagnetic survey satellites consisting of at least four satellites are planned to be launched in 2023-2024</div>
									<div class="btn">
										<span>View More</span><i></i>
									</div>
								</a>
							</div>
							<div class="cnav">
								<li><a href="introduction.html">
										<h4>Introduction</h4>
										<i></i>
									</a></li>
								<li><a href="objectives.html">
										<h4>MSS Objectives</h4>
										<i></i>
									</a></li>
								<li><a href="illustration.html">
										<h4>Orbit Illustration</h4>
										<i></i>
									</a></li>
								<li><a href="collaboration.html">
										<h4>Collaboration</h4>
										<i></i>
									</a></li>
							</div>
						</div>
					</div>
					<div class="nav-content Hide" _t_nav="3" id="3">
						<div class="item-nav">
							<div class="left">
								<a href="">
									<div class="ntitle">
										<h3>Instruments</h3>
									</div>
									<div class="img">
										<img src="images/instruments.png" alt="" />
									</div>
									<div class="text">Macau science Satellite-1 mainly aims to obtain the information of different layers of the Earth’s system in the South Atlantic by detecting the geomagnetic anomaly area</div>
								</a>
							</div>
							<div class="cnav cnav1">
								<li><a href="javascript:;" class="cur">
										<h4>MSS-1-A</h4>
										<i></i>
									</a></li>
								<li><a href="javascript:;">
										<h4>MSS-1-B</h4>
										<i></i>
									</a></li>
							</div>
							<div class="cnav cnav2 w25">
								<ul class="cnav-show cnav20 cur">
									<li><a href="mssa_CDS.html">
											<h4>CDSM</h4>
											<i></i>
										</a></li>
									<li><a href="mssa_FGM.html">
											<h4>FGM</h4>
											<i></i>
										</a></li>
									<li><a href="mssa_EPD.html">
											<h4>EPD</h4>
											<i></i>
										</a></li>
									<li><a href="mssa_VFM.html">
											<h4>VFM</h4>
											<i></i>
										</a></li>
									<li><a href="mssa_ASC.html">
											<h4>ASC</h4>
											<i></i>
										</a></li>
									<li><a href="mssa_GNS.html">
											<h4>GNSS</h4>
											<i></i>
										</a></li>
									<li><a href="mssa_SLR.html">
											<h4>SLR</h4>
											<i></i>
										</a></li>
								</ul>
								<ul class="cnav-show cnav21">
									<li><a href="mssb_EPD.html">
											<h4>EPD</h4>
											<i></i>
										</a></li>
									<li><a href="mssb_SXD.html">
											<h4>SXD</h4>
											<i></i>
										</a></li>
								</ul>
							</div>
						</div>
					</div>

					<div class="nav-content Hide" _t_nav="4" id="4">
						<div class="item-nav">
							<div class="left w50">
								<a href="data.html">
									<div class="ntitle">
										<h3>DATA ACCESS</h3>
									</div>
									<div class="img">
										<img src="images/data.png" alt="" />
									</div>
									<div class="text">The access and use of MSS-1 products are regulated by MSS-1's Data Policy and subject to the acceptance of the specific Terms and Conditions.</div>
									<div class="btn">
										<span>View More</span><i></i>
									</div>
								</a>
							</div>
							<div class="cnav">
								<li><a href="data.html">
										<h4>Data Access</h4>
										<i></i>
									</a></li>
								<li><a href="handbook.html">
										<h4>Product Data Handbook</h4>
										<i></i>
									</a></li>
							</div>
						</div>
					</div>

					<div class="nav-content Hide" _t_nav="5" id="5">
						<div class="item-nav">
							<div class="left w50">
								<a href="books.html">
									<div class="ntitle">
										<h3>PUBLICATIONS</h3>
									</div>
									<div class="img">
										<img src="images/publication.png" alt="" />
									</div>
									<div class="text">XU, Qi, et al. The Dependence of the Venusian Induced Magnetosphere on the Interplanetary Magnetic Field: An MHD Study. The Astrophysical Journal, 2022, 931.2: 95.</div>
									<div class="btn">
										<span>View More</span><i></i>
									</div>
								</a>
							</div>
							<div class="cnav">
								<li><a href="geodynamo.html">
										<h4>Geodynamo</h4>
										<i></i>
									</a></li>
								<li><a href="modeling.html">
										<h4>Global Modeling</h4>
										<i></i>
									</a></li>
								<li><a href="lithosphere.html">
										<h4>Lithosphere</h4>
										<i></i>
									</a></li>
								<li><a href="mantle.html">
										<h4>Mantle</h4>
										<i></i>
									</a></li>
								<li><a href="ocean.html">
										<h4>Ocean</h4>
										<i></i>
									</a></li>
								<li><a href="environment.html">
										<h4>Space Environment</h4>
										<i></i>
									</a></li>
								<li><a href="team.html">
									<h4>Scientific Teams</h4>
									<i></i>
								</a>
								</li>
							</div>
						</div>
					</div>

					<div class="nav-content Hide" _t_nav="6" id="6">
						<div class="item-nav">
							<div class="left w50">
								<a href="modeling.html">
									<div class="ntitle">
										<h3>News</h3>
									</div>
									<div class="img">
										<img src="images/news.png" alt="" />
									</div>
									<div class="text">Core magnetic field map of radial component Br at Earth surface (left) and Core-Mantle Boundary (CMB) (right), given by model up to degree 13</div>
									<div class="btn">
										<span>View More</span><i></i>
									</div>
								</a>
							</div>
							<div class="cnav cnav1">
								<li><a href="books.html">
										<h4>MSS Publications</h4>
										<i></i>
									</a></li>
								<li><a href="news.html">
										<h4>News</h4>
										<i></i>
									</a></li>
								<li><a href="meeting.html">
										<h4>Events</h4>
										<i></i>
									</a></li>
							</div>
							
						</div>
					</div>

				</div>
			</div>
		</div>

		<div class="header-height"></div>
<script>
	app.controller('GnssCtrl', [ '$rootScope', '$scope', '$timeout', function($rootScope, $scope, $timeout) {
		$('#body_main').removeClass('inside-pages');
	} ])
</script>

<div class="section">
	<div class="page-path">
		<div class="content">
			<a href="index.jsp">Home</a>
			>
			<a href="#">Instruments</a>
			>
			<a href="#">MSS-1-A</a>
			>
			<a href="#">VFM</a>
		</div>
	</div>
</div>


<div class="section" style="background-color: #fff;">
	<div class="content product-mss">
		<div class="title-style">
			<h2>Vector Field Magnetometer (VFM)</h2>
			<div class="line"></div>
		</div>
		<br> 
		<div class="text-center"><img src="images/instruments01.png" alt="" /></div> <br>
		<p>The VFM is the latest generation of the Vector Field Magnetometer (VFM) that has flown on a number of other satellite missions. The SIG also manufacture the Advanced Stellar Compass (ASC) that is used for attitude control on a large number of satellite missions. The VFM inherits from the VFM and from the Advanced Stellar Compass the technology and methodology to select and to qualify the components and the instrument for use in space. The VFM has successfully passed all qualification tests. The Sensor Unit (SU) used in the VFM is similar to sensor used on a previous ESA mission (Proba 2) and the Electronics Unit (EU) is similar to another ESA mission (Swarm).</p>
		<p>The VFM was originally designed and developed to fly on-board the Danish Geomagnetic Research Satellite Ørsted after a number of successful sounding rocket flights. The VFM has been procured by the following sounding rocket projects: CUSP, SEC/Esa, Substorm GEOS, COROBIER, AF-VB-55, Centaur 1 and 2, TOR, Polar Arcs, Plasma Turbulence, NOON CUSP, CRIT II, and Auroral Turbulence 1 and 2, THUNDERSTORM, DEOS 1 and 2. The PPM has been procured by the following sounding rocket projects: SEC 1, CUSP 1, IAC 75, CUSP 2, SEC/Esa 2, IAC 77 1 and 2.</p>
		<p>Since then, the Fluxgate Magnetometer (VFM) has evolved into a more compact and sophisticated instrument that has flown on Astrid-2 and CHAMP and is flying on Ørsted, SAC-C, PROBA-2 and the Swarm satellite missions.</p>

	</div>
</div>


<div class="footer">
			<div class="content">
				<div class="top">
					<div class="footer-nav">
						<a href="introduction.html">Mission</a>
						<a href="mssa_CDS.html">Instruments</a>
						<a href="data.html">Data</a>
						<a href="team.html">Science</a>
						<a href="news.html">News</a>
					</div>
				</div>
				<div class="bottom">
					<div class="copy">
						Copyright © 2022-2023 澳门科技大学版权所有&nbsp;&nbsp;	E-mail:mss_service@must.edu.mo
					</div>
				</div>
			</div>
		</div>


		<div class="aside-top"><a href="javascript:;"></a></div>




		<!--JS-->
		<script type="text/javascript" src="js/jquery.min.js"></script>
		<script type="text/javascript" src="js/swiper.min.js"></script>
		<script type="text/javascript" src="js/common.js"></script>
		<script type="text/javascript" src="js/wow.min.js"></script>
		<script type="text/javascript">
			if (!(/msie [6|7|8|9]/i.test(navigator.userAgent))) {
				new WOW().init();
			};
		
			
			
		</script>

	</div>
	</body>
	
</html>




