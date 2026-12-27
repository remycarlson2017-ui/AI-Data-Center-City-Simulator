# AI Data Center City Simulator

Compare electricity, direct water consumption, electricity-related CO₂ and a separate household bill scenario. Open the sidebar to change assumptions. The Miami example and manual mode work without credentials.

## Run locally

Use Python 3.12. Run `pip install -r requirements.txt` and `streamlit run app.py`. Run `python test_city.py` for the dashboard smoke test.

## Streamlit Community Cloud

Select this repository, branch `main`, entrypoint `app.py`. For optional Census + EIA lookup add `CENSUS_API_KEY = "your-key"` to Streamlit Secrets. Keep credentials out of Git. If the public sources are unavailable, use manual inputs.

## Interpretation

The model uses the uploaded scenario's defaults of 100 MW, 75% average load, 1.4 PUE and 0.36 L/IT kWh. Commercial electricity accounts for estimated building counts. Both baseline and facility emissions use kWh × state kg CO₂/kWh ÷ 1,000 for metric tons. State factors are embedded from State_Carbon_2023.csv. Floor area and count assumptions are illustrative. The water baseline retains 82 gallons per household per day as a model assumption.

The default $216 annual increase is a Maryland benchmark reported by [NPR](https://www.wyomingpublicmedia.org/2026-10-04/how-much-are-ai-data-centers-adding-to-your-electricity-bill). This independent scenario does not estimate the rate effect of a specific project. Choose $0 for no cost transfer.
