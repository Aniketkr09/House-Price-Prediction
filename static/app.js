(() => {
    const dataNode = document.getElementById("market-data");
    if (!dataNode) return;

    const markets = JSON.parse(dataNode.textContent);
    const byName = new Map(markets.map((market) => [market.location, market]));
    const citySelect = document.getElementById("location");
    const areaInput = document.getElementById("area_sqft");
    const bedroomsInput = document.getElementById("bedrooms");
    const bathroomsInput = document.getElementById("bathrooms");
    const floorInput = document.getElementById("floor");
    const adjustmentInput = document.getElementById("adjustment");
    const adjustmentOutput = document.getElementById("adjustment-output");
    const profileSummary = document.getElementById("profile-summary");
    const slider = document.getElementById("area-slider");
    const output = document.getElementById("area-output");
    const estimate = document.getElementById("estimate-value");
    const estimateMeta = document.getElementById("estimate-meta");
    const rateLabel = document.getElementById("benchmark-rate");
    const changeLabel = document.getElementById("quarter-change");
    const chart = document.getElementById("market-chart");
    const cards = [...document.querySelectorAll(".city-card")];
    const submitted = document.getElementById("estimate-form").dataset.submitted === "true";
    const submitLabel = document.querySelector(".submit-button span:first-child");
    const currency = new Intl.NumberFormat("en-IN", {
        style: "currency", currency: "INR", maximumFractionDigits: 0,
    });

    function renderEstimate() {
        const market = byName.get(citySelect.value);
        const area = Number(areaInput.value);
        if (!market || !Number.isFinite(area) || area <= 0) return;
        const adjustment = Number(adjustmentInput.value);
        const adjustedRate = Number(market.price_per_sqft_inr) * (1 + adjustment / 100);
        output.value = `${area.toLocaleString("en-IN")} sq ft`;
        output.textContent = output.value;
        if (submitted) {
            estimate.textContent = currency.format(area * adjustedRate);
            estimateMeta.textContent = `${area.toLocaleString("en-IN")} sq ft · ${market.location}`;
            submitLabel.textContent = "Recalculate estimate";
        }
        rateLabel.innerHTML = `${currency.format(adjustedRate)} <small>/ sq ft</small>`;
        adjustmentOutput.value = `${adjustment > 0 ? "+" : ""}${adjustment}%`;
        adjustmentOutput.textContent = adjustmentOutput.value;
        adjustmentInput.style.setProperty("--progress", `${(adjustment + 30) / 60 * 100}%`);
        const features = [...document.querySelectorAll('input[name="facilities"]:checked')].map((input) => input.value);
        profileSummary.textContent = `${bedroomsInput.value} bed · ${bathroomsInput.value} bath · ${floorInput.options[floorInput.selectedIndex].text}${features.length ? ` · ${features.join(", ")}` : ""}`;
        const change = Number(market.qoq_change_percent);
        changeLabel.textContent = `${change > 0 ? "+" : ""}${change}% QoQ`;
        changeLabel.classList.toggle("negative", change < 0);
        cards.forEach((card) => card.classList.toggle("active", card.dataset.city === market.location));
        chart.querySelectorAll(".chart-row").forEach((row) => {
            row.classList.toggle("selected", row.dataset.city === market.location);
        });
    }

    function renderChart() {
        const maximum = Math.max(...markets.map((market) => Number(market.price_per_sqft_inr)));
        chart.replaceChildren(...markets.map((market) => {
            const row = document.createElement("button");
            row.type = "button";
            row.className = "chart-row";
            row.dataset.city = market.location;
            row.setAttribute("aria-label", `${market.location}, ${currency.format(Number(market.price_per_sqft_inr))} per square foot`);
            const label = document.createElement("span");
            label.className = "chart-city";
            label.textContent = market.location;
            const bars = document.createElement("span");
            bars.className = "chart-bars";
            const previous = document.createElement("i");
            previous.className = "bar bar-q2";
            previous.style.width = `${Number(market.previous_price_per_sqft_inr) / maximum * 100}%`;
            const current = document.createElement("i");
            current.className = "bar bar-q3";
            current.style.width = `${Number(market.price_per_sqft_inr) / maximum * 100}%`;
            bars.append(previous, current);
            const value = document.createElement("span");
            value.className = "chart-value";
            value.textContent = Math.round(Number(market.price_per_sqft_inr)).toLocaleString("en-IN");
            row.append(label, bars, value);
            row.addEventListener("click", () => {
                citySelect.value = market.location;
                renderEstimate();
            });
            return row;
        }));
    }

    function syncArea(source) {
        let value = Number(source.value);
        if (!Number.isFinite(value)) return;
        value = Math.min(20000, Math.max(200, value));
        areaInput.value = String(value);
        slider.value = String(Math.min(10000, value));
        const percent = (Number(slider.value) - Number(slider.min)) / (Number(slider.max) - Number(slider.min)) * 100;
        slider.style.setProperty("--progress", `${percent}%`);
        renderEstimate();
    }

    renderChart();
    citySelect.addEventListener("change", renderEstimate);
    areaInput.addEventListener("input", () => syncArea(areaInput));
    slider.addEventListener("input", () => syncArea(slider));
    adjustmentInput.addEventListener("input", renderEstimate);
    [bedroomsInput, bathroomsInput, floorInput].forEach((input) => input.addEventListener("change", renderEstimate));
    document.querySelectorAll('input[name="facilities"]').forEach((input) => input.addEventListener("change", renderEstimate));
    cards.forEach((card) => card.addEventListener("click", () => {
        citySelect.value = card.dataset.city;
        renderEstimate();
        document.querySelector(".calc-card").scrollIntoView({ behavior: "smooth", block: "center" });
    }));
    syncArea(areaInput);
    renderEstimate();
})();
