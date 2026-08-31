/*********************************
 * GLOBAL STATE
 *********************************/
let selectedVehicle = "";
let co2SpeedChart = null;
let yearlyChart = null;
let forecastChart = null;

// slider globals
let baseCo2 = 0;
let ecoCo2 = 0;

/*********************************
 * DOM REFERENCES
 *********************************/
const inputBox = document.getElementById("inputBox");
const resultBox = document.getElementById("resultBox");

const carForm = document.getElementById("carForm");
const bikeForm = document.getElementById("bikeForm");
const formTitle = document.getElementById("formTitle");

const carMake = document.getElementById("carMake");
const carModel = document.getElementById("carModel");
const carYear = document.getElementById("carYear");

const bikeCompany = document.getElementById("bikeCompany");
const bikeVariant = document.getElementById("bikeVariant");

const mileage = document.getElementById("mileage");
const co2 = document.getElementById("co2");
const ecoSpeed = document.getElementById("ecoSpeed");
const gain = document.getElementById("gain");
const co2Level = document.getElementById("co2Level");
const note = document.getElementById("note");

const ecoMileage = document.getElementById("ecoMileage");
const ecoCo2Elem = document.getElementById("ecoCo2");

const yearlyNormal = document.getElementById("yearlyNormal");
const yearlyEco = document.getElementById("yearlyEco");
const yearlySaved = document.getElementById("yearlySaved");
const trees = document.getElementById("trees");

const kmSlider = document.getElementById("kmSlider");
const kmValue = document.getElementById("kmValue");

const driverType = document.getElementById("driverType");
const ecoScore = document.getElementById("ecoScore");
const aiCo2 = document.getElementById("aiCo2");

const co2SpeedChartCanvas = document.getElementById("co2SpeedChartCanvas");
const yearlyChartCanvas = document.getElementById("yearlyChartCanvas");
const forecastCanvas = document.getElementById("forecastChart");

// hide result & forecast on load
resultBox.style.display = "none";

/*********************************
 * VEHICLE SELECTION
 *********************************/
function selectVehicle(vehicle) {
  selectedVehicle = vehicle;

  inputBox.style.display = "block";
  resultBox.style.display = "none";

  carForm.style.display = vehicle === "car" ? "block" : "none";
  bikeForm.style.display = vehicle === "bike" ? "block" : "none";

  formTitle.innerText =
    vehicle === "car" ? "Enter Car Details" : "Enter Bike Details";
}

/*********************************
 * PREDICT
 *********************************/
function predict() {
  if (!selectedVehicle) {
    alert("Please select a vehicle first");
    return;
  }

  const payload = { vehicle: selectedVehicle };

  if (selectedVehicle === "car") {
    payload.make = carMake.value.trim();
    payload.model = carModel.value.trim();
    payload.year = Number(carYear.value);

    if (!payload.make || !payload.model || !payload.year) {
      alert("Fill all car details");
      return;
    }
  }

  if (selectedVehicle === "bike") {
    payload.company = bikeCompany.value.trim();
    payload.variant = bikeVariant.value.trim();

    if (!payload.company || !payload.variant) {
      alert("Fill company and variant");
      return;
    }
  }

  fetch("/predict", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload)
  })
    .then(res => res.json())
    .then(data => {
      if (data.error) {
        alert(data.error);
        return;
      }
      showResults(data);
    })
    .catch(err => {
      console.error(err);
      alert("Prediction failed");
    });
}

/*********************************
 * SHOW RESULTS
 *********************************/
function showResults(data) {
  resultBox.style.display = "block";

  mileage.innerText = data.predicted_mileage + " km/l";
  co2.innerText = data.carbon + " g/km";
  ecoSpeed.innerText = data.eco_speed + " km/h";
  gain.innerText = data.gain;
  co2Level.innerText = data.co2_level;
  note.innerText = data.note;

  ecoMileage.innerText = data.eco_mileage + " km/l";
  ecoCo2Elem.innerText = data.eco_carbon + " g/km";

  yearlyNormal.innerText = data.yearly.normal + " kg";
  yearlyEco.innerText = data.yearly.eco + " kg";
  yearlySaved.innerText = data.yearly.saved + " kg";
  trees.innerText = data.yearly.trees + " trees 🌳";

  // AI insights
  driverType.innerText = data.ai_behavior.driver_type;
  ecoScore.innerText = data.ai_behavior.eco_score;
  aiCo2.innerText = data.ai_behavior.ai_co2;

  // slider base
  baseCo2 = data.carbon;
  ecoCo2 = data.eco_carbon;
  kmSlider.value = 12000;
  kmValue.innerText = 12000;

  drawCo2SpeedChart(data.co2_vs_speed);
  drawYearlyChart(data.yearly);

  if (data.forecast) {
    drawForecastChart(
      data.forecast.past,
      data.forecast.future_7
    );
  }
}

/*********************************
 * WHAT-IF SLIDER
 *********************************/
function updateWhatIf(km) {
  km = Number(km);
  kmValue.innerText = km;

  if (!baseCo2 || !ecoCo2) return;

  const normal = (baseCo2 * km) / 1000;
  const eco = (ecoCo2 * km) / 1000;
  const saved = normal - eco;
  const treeCount = saved / 21;

  yearlyNormal.innerText = normal.toFixed(1) + " kg";
  yearlyEco.innerText = eco.toFixed(1) + " kg";
  yearlySaved.innerText = saved.toFixed(1) + " kg";
  trees.innerText = treeCount.toFixed(1) + " trees 🌳";
}

/*********************************
 * CHARTS
 *********************************/
function drawCo2SpeedChart(graph) {
  if (co2SpeedChart) co2SpeedChart.destroy();

  co2SpeedChart = new Chart(co2SpeedChartCanvas, {
    type: "line",
    data: {
      labels: graph.speed.map(s => s + " km/h"),
      datasets: [{
        data: graph.co2,
        borderColor: "#16a34a",
        backgroundColor: "rgba(22,163,74,0.15)",
        fill: true,
        tension: 0.35
      }]
    },
    options: {
      responsive: true,
      plugins: { legend: { display: false } }
    }
  });
}

function drawYearlyChart(yearly) {
  if (yearlyChart) yearlyChart.destroy();

  yearlyChart = new Chart(yearlyChartCanvas, {
    type: "bar",
    data: {
      labels: ["Normal", "Eco"],
      datasets: [{
        data: [yearly.normal, yearly.eco],
        backgroundColor: ["#ef4444", "#22c55e"]
      }]
    },
    options: {
      responsive: true,
      plugins: { legend: { display: false } }
    }
  });
}

function drawForecastChart(past, future) {
  if (forecastChart) forecastChart.destroy();

  const labels = [
    ...past.map((_, i) => `Day ${i + 1}`),
    ...future.map((_, i) => `+${i + 1}`)
  ];

  forecastChart = new Chart(forecastCanvas, {
    type: "line",
    data: {
      labels,
      datasets: [
        {
          label: "Past CO₂",
          data: past,
          borderColor: "#16a34a",
          backgroundColor: "rgba(22,163,74,0.2)",
          fill: true,
          tension: 0.35
        },
        {
          label: "Forecast CO₂",
          data: [...Array(past.length).fill(null), ...future],
          borderColor: "#f59e0b",
          borderDash: [6, 4],
          tension: 0.35,
          fill: false
        }
      ]
    },
    options: {
      responsive: true,
      plugins: {
        legend: { display: true }
      }
    }
  });
}
function runChronosForecast() {
  const raw = document.getElementById("co2Input").value.trim();

  if (!raw) {
    alert("Enter CO₂ values first");
    return;
  }

  const series = raw
    .split(",")
    .map(v => Number(v.trim()))
    .filter(v => !isNaN(v));

  if (series.length < 5) {
    alert("Enter at least 5 valid CO₂ values");
    return;
  }

  fetch("/forecast", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ co2_series: series })
  })
    .then(res => res.json())
    .then(data => {
      if (data.error) {
        alert(data.error);
        return;
      }

      drawForecastChart(series, data.forecast_7);
    })
    .catch(() => alert("Chronos forecast failed"));
}
let lowestCO2 = Infinity;
let bestRouteIndex = 0;

// find eco route
data.routes.forEach((route, index) => {
    if (route.co2 < lowestCO2) {
        lowestCO2 = route.co2;
        bestRouteIndex = index;
    }
});

// calculate savings
let ecoRoute = data.routes[bestRouteIndex];
let altRoute = data.routes[bestRouteIndex === 0 ? 1 : 0];
let savedCO2 = (altRoute.co2 - ecoRoute.co2).toFixed(2);

// show AI recommendation
const rec = document.getElementById("ecoRecommendation");
if (rec) {
    rec.style.display = "block";
    rec.innerHTML =
        "🌱 AI Recommendation: Take the Eco Route<br>" +
        "Distance: " + (ecoRoute.summary.distance/1000).toFixed(2) + " km<br>" +
        "CO₂ Emission: " + ecoRoute.co2.toFixed(2) + " kg<br>" +
        "CO₂ Saved vs other route: " + savedCO2 + " kg";
}
//let ecoRoute = data.routes[data.best_route];

let altIndex = data.best_route === 0 ? 1 : 0;
//let altRoute = data.routes[altIndex];

const comparisonPanel = document.getElementById("routeComparison");

if (comparisonPanel) {

    comparisonPanel.style.display = "block";

    document.getElementById("ecoRouteInfo").innerHTML =
        "🟢 <b>Eco Route</b><br>" +
        "Distance: " + (ecoRoute.summary.distance / 1000).toFixed(2) + " km<br>" +
        "CO₂: " + ecoRoute.co2.toFixed(2) + " kg";

    if (altRoute) {

        document.getElementById("altRouteInfo").innerHTML =
            "🔵 <b>Alternative Route</b><br>" +
            "Distance: " + (altRoute.summary.distance / 1000).toFixed(2) + " km<br>" +
            "CO₂: " + altRoute.co2.toFixed(2) + " kg";

        let saved = (altRoute.co2 - ecoRoute.co2).toFixed(2);

        document.getElementById("co2Saved").innerHTML =
            "🌱 CO₂ Saved: " + saved + " kg";

    }

}


// draw routes
data.routes.forEach((route, index) => {

    let decoded = polyline.decode(route.geometry);
    let coords = decoded.map(c => [c[0], c[1]]);

    let color = index === data.best_route ? "green" : "blue";

    let line = L.polyline(coords, { color: color, weight: 6 })
        .bindPopup(
            "Distance: " + (route.summary.distance / 1000).toFixed(2) + " km<br>" +
            "CO₂: " + route.co2.toFixed(2) + " kg"
        )
        .addTo(map);

    map.fitBounds(line.getBounds());

    // start marker
    L.marker(coords[0]).addTo(map).bindPopup("Start");

    // destination marker
    L.marker(coords[coords.length - 1]).addTo(map).bindPopup("Destination");
});