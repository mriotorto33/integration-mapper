--
-- PostgreSQL database dump
--

\restrict H6WiAG5sEHokhCYzenE2PWa5ffXTT6IRWhkgIahOf1BEejmmwRWZezxDWTufyst

-- Dumped from database version 16.16
-- Dumped by pg_dump version 16.16

SET statement_timeout = 0;
SET lock_timeout = 0;
SET idle_in_transaction_session_timeout = 0;
SET client_encoding = 'UTF8';
SET standard_conforming_strings = on;
SELECT pg_catalog.set_config('search_path', '', false);
SET check_function_bodies = false;
SET xmloption = content;
SET client_min_messages = warning;
SET row_security = off;

--
-- Data for Name: survey_runs; Type: TABLE DATA; Schema: public; Owner: -
--

SET SESSION AUTHORIZATION DEFAULT;

ALTER TABLE public.survey_runs DISABLE TRIGGER ALL;

COPY public.survey_runs (id, started_at, finished_at, status, config) FROM stdin;
1	2026-11-18 18:12:54.771472+00	2026-11-18 18:13:03.77116+00	success	{"max_pages": 2, "max_tokens": 100000, "tokens_used": 46513, "pages_fetched": 1, "failed_sources": [], "skipped_sources": [], "inserted_versions": 94}
2	2026-11-18 18:13:21.340385+00	2026-11-18 18:13:24.496966+00	success	{"max_pages": 2, "max_tokens": 300000, "tokens_used": 218125, "pages_fetched": 1, "failed_sources": [], "skipped_sources": [], "inserted_versions": 24}
3	2026-11-18 18:13:40.517604+00	2026-11-18 18:14:22.761283+00	success	{"max_pages": 8, "max_tokens": 300000, "tokens_used": 153352, "pages_fetched": 7, "failed_sources": [], "skipped_sources": [], "inserted_versions": 11}
4	2026-11-18 18:16:11.413705+00	2026-11-18 18:16:37.463482+00	success	{"max_pages": 3, "max_tokens": 200000, "tokens_used": 17987, "pages_fetched": 2, "failed_sources": [], "skipped_sources": [], "inserted_versions": 2}
5	2026-11-18 18:31:51.389377+00	2026-11-18 18:33:19.388145+00	success	{"max_pages": 4, "max_tokens": 300000, "tokens_used": 26646, "pages_fetched": 3, "failed_sources": [], "skipped_sources": [], "inserted_versions": 10, "extraction_by_source": {"uy-citibank-pagos": {"claims_valid": 1, "claims_received": 1, "claims_discarded": 0, "channels_discarded": 0}, "mx-bbva-host-to-host": {"claims_valid": 1, "claims_received": 1, "claims_discarded": 0, "channels_discarded": 0}, "mx-contpaqi-carta-tecnica": {"claims_valid": 6, "claims_received": 6, "claims_discarded": 0, "channels_discarded": 0}}, "sources_sin_datos_validos": []}
6	2026-11-19 11:51:23.485026+00	2026-11-19 11:52:14.093447+00	success	{"max_pages": 2, "max_tokens": 100000, "tokens_used": 0, "pages_fetched": 0, "failed_sources": [], "skipped_sources": [], "inserted_versions": 0, "extraction_by_source": {"mx-odoo-external-api": {"claims_valid": 0, "claims_received": 0, "claims_discarded": 0, "channels_discarded": 0}}, "sources_sin_datos_validos": []}
7	2026-11-19 14:24:16.371324+00	2026-11-19 14:24:16.4963+00	success	{"applied": 1}
8	2026-11-19 14:36:37.614783+00	2026-11-19 14:36:51.325131+00	success	{"max_pages": 20, "max_tokens": 1000000, "tokens_used": 0, "pages_fetched": 3, "failed_sources": [], "skipped_sources": [], "inserted_versions": 0, "extraction_by_source": {"mx-alegra-api": {"claims_valid": 0, "claims_received": 0, "claims_discarded": 0, "channels_discarded": 0, "channels_quote_rejected": 0, "channel_quote_reject_reasons": []}, "mx-aspel-prod-ficha": {"claims_valid": 0, "claims_received": 0, "claims_discarded": 0, "channels_discarded": 0, "channels_quote_rejected": 0, "channel_quote_reject_reasons": []}, "mx-aspel-sae-base-datos": {"claims_valid": 0, "claims_received": 0, "claims_discarded": 0, "channels_discarded": 0, "channels_quote_rejected": 0, "channel_quote_reject_reasons": []}}, "sources_sin_datos_validos": []}
9	2026-11-19 14:38:55.762537+00	2026-11-19 14:40:02.259347+00	success	{"max_pages": 3, "max_tokens": 400000, "tokens_used": 199033, "pages_fetched": 3, "failed_sources": [], "skipped_sources": [], "inserted_versions": 4, "extraction_by_source": {"mx-alegra-api": {"claims_valid": 1, "claims_received": 1, "claims_discarded": 0, "channels_discarded": 0, "channels_quote_rejected": 0, "channel_quote_reject_reasons": []}, "mx-aspel-prod-ficha": {"claims_valid": 1, "claims_received": 1, "claims_discarded": 0, "channels_discarded": 0, "channels_quote_rejected": 0, "channel_quote_reject_reasons": []}, "mx-aspel-sae-base-datos": {"claims_valid": 1, "claims_received": 1, "claims_discarded": 0, "channels_discarded": 0, "channels_quote_rejected": 0, "channel_quote_reject_reasons": []}}, "sources_sin_datos_validos": []}
10	2026-11-19 14:49:46.90676+00	2026-11-19 14:49:47.014798+00	success	{"max_pages": 20, "max_tokens": 1000000, "tokens_used": 0, "pages_fetched": 2, "failed_sources": [], "skipped_sources": [], "inserted_versions": 0, "extraction_by_source": {"uy-prometeo-llms": {"claims_valid": 0, "claims_received": 0, "claims_discarded": 0, "channels_discarded": 0, "channels_quote_rejected": 0, "channel_quote_reject_reasons": []}, "uy-bcu-informacion-contable": {"claims_valid": 0, "claims_received": 0, "claims_discarded": 0, "channels_discarded": 0, "channels_quote_rejected": 0, "channel_quote_reject_reasons": []}}, "sources_sin_datos_validos": []}
11	2026-11-19 14:50:49.62667+00	2026-11-19 14:51:26.223898+00	success	{"max_pages": 3, "max_tokens": 300000, "tokens_used": 52703, "pages_fetched": 2, "failed_sources": [], "skipped_sources": [], "inserted_versions": 4, "extraction_by_source": {"uy-prometeo-llms": {"claims_valid": 3, "claims_received": 3, "claims_discarded": 0, "channels_discarded": 0, "channels_quote_rejected": 0, "channel_quote_reject_reasons": []}, "uy-bcu-informacion-contable": {"claims_valid": 1, "claims_received": 1, "claims_discarded": 0, "channels_discarded": 0, "channels_quote_rejected": 0, "channel_quote_reject_reasons": []}}, "sources_sin_datos_validos": []}
12	2026-11-19 15:57:35.103971+00	2026-11-19 15:57:56.460805+00	success	{"max_pages": 2, "max_tokens": 100000, "tokens_used": 5762, "pages_fetched": 1, "failed_sources": [], "skipped_sources": [], "inserted_versions": 0, "extraction_by_source": {"mx-fintoc-movements-v1": {"claims_valid": 0, "claims_received": 0, "claims_discarded": 0, "channels_discarded": 0, "channels_quote_rejected": 0, "channel_quote_reject_reasons": []}}, "sources_sin_datos_validos": []}
13	2026-11-19 17:17:18.766246+00	2026-11-19 17:17:18.832988+00	success	{"max_pages": 2, "max_tokens": 100000, "tokens_used": 5762, "pages_fetched": 1, "failed_sources": [], "skipped_sources": [], "inserted_versions": 0, "extraction_by_source": {"mx-fintoc-movements-v1": {"claims_valid": 0, "claims_received": 0, "claims_discarded": 0, "channels_discarded": 0, "channels_quote_rejected": 0, "channel_quote_reject_reasons": []}}, "sources_sin_datos_validos": []}
14	2026-11-19 17:22:02.93284+00	2026-11-19 17:22:03.016294+00	success	{"max_pages": 2, "max_tokens": 100000, "tokens_used": 5762, "pages_fetched": 1, "failed_sources": [], "skipped_sources": [], "inserted_versions": 0, "extraction_by_source": {"mx-fintoc-movements-v1": {"claims_valid": 0, "claims_received": 0, "claims_discarded": 0, "channels_discarded": 0, "channels_quote_rejected": 0, "channel_quote_reject_reasons": []}}, "sources_sin_datos_validos": []}
15	2026-11-19 17:24:08.169825+00	2026-11-19 17:24:24.61835+00	success	{"max_pages": 2, "max_tokens": 100000, "tokens_used": 5645, "pages_fetched": 1, "failed_sources": [], "skipped_sources": [], "inserted_versions": 0, "extraction_by_source": {"mx-fintoc-movements-v1": {"claims_valid": 0, "claims_received": 0, "claims_discarded": 0, "channels_discarded": 0, "channels_quote_rejected": 0, "channel_quote_reject_reasons": []}}, "sources_sin_datos_validos": []}
16	2026-11-19 17:41:44.371487+00	2026-11-19 17:41:44.371487+00	success	{"origin": "api_spec", "source_id": "mx-fintoc-movements-v1", "channel_type": "api", "counterparty": "Fintoc"}
17	2026-11-19 19:23:27.473494+00	2026-11-19 19:23:40.878193+00	success	{"max_pages": 20, "max_tokens": 1000000, "tokens_used": 0, "pages_fetched": 4, "failed_sources": [], "skipped_sources": [], "inserted_versions": 0, "extraction_by_source": {"uy-itau-formato-upload": {"claims_valid": 0, "claims_received": 0, "claims_discarded": 0, "channels_discarded": 0, "channels_quote_rejected": 0, "channel_quote_reject_reasons": []}, "mx-aspel-layouts-iconet": {"claims_valid": 0, "claims_received": 0, "claims_discarded": 0, "channels_discarded": 0, "channels_quote_rejected": 0, "channel_quote_reject_reasons": []}, "uy-brou-formato-proveedores": {"claims_valid": 0, "claims_received": 0, "claims_discarded": 0, "channels_discarded": 0, "channels_quote_rejected": 0, "channel_quote_reject_reasons": []}, "mx-contpaqi-bancos-importacion": {"claims_valid": 0, "claims_received": 0, "claims_discarded": 0, "channels_discarded": 0, "channels_quote_rejected": 0, "channel_quote_reject_reasons": []}}, "sources_sin_datos_validos": []}
18	2026-11-19 19:24:31.867937+00	2026-11-19 19:25:46.273891+00	success	{"max_pages": 4, "max_tokens": 150000, "tokens_used": 134724, "pages_fetched": 4, "failed_sources": [], "skipped_sources": [], "inserted_versions": 29, "extraction_by_source": {"uy-itau-formato-upload": {"claims_valid": 9, "claims_received": 9, "claims_discarded": 0, "channels_discarded": 0, "channels_quote_rejected": 0, "channel_quote_reject_reasons": []}, "mx-aspel-layouts-iconet": {"claims_valid": 15, "claims_received": 15, "claims_discarded": 0, "channels_discarded": 0, "channels_quote_rejected": 0, "channel_quote_reject_reasons": []}, "uy-brou-formato-proveedores": {"claims_valid": 11, "claims_received": 11, "claims_discarded": 0, "channels_discarded": 0, "channels_quote_rejected": 0, "channel_quote_reject_reasons": []}, "mx-contpaqi-bancos-importacion": {"claims_valid": 2, "claims_received": 2, "claims_discarded": 0, "channels_discarded": 0, "channels_quote_rejected": 0, "channel_quote_reject_reasons": []}}, "sources_sin_datos_validos": []}
19	2026-11-19 19:46:07.242547+00	2026-11-19 19:46:07.382276+00	success	{"applied": 11}
20	2026-11-19 20:12:20.578939+00	2026-11-19 20:12:20.618629+00	success	{"reason": "reclasificación manual", "counterparty_version_id": 173}
21	2026-11-19 20:12:21.879113+00	2026-11-19 20:12:21.922151+00	success	{"reason": "reclasificación manual", "counterparty_version_id": 174}
22	2026-11-19 20:12:23.663361+00	2026-11-19 20:12:23.721214+00	success	{"reason": "reclasificación manual", "counterparty_version_id": 175}
23	2026-11-19 20:12:25.117111+00	2026-11-19 20:12:25.157232+00	success	{"reason": "reclasificación manual", "counterparty_version_id": 176}
24	2026-11-19 20:30:11.163695+00	2026-11-19 20:30:11.243151+00	success	{"reason": "reclasificación manual", "counterparty_version_id": 177}
25	2026-11-20 17:51:59.134661+00	2026-11-20 17:54:46.287068+00	completed_partial	{"max_pages": 20, "max_tokens": 1000000, "tokens_used": 522514, "pages_fetched": 20, "failed_sources": [], "skipped_sources": [{"reason": "tope de páginas de la corrida", "source_id": "uy-dlocal-batch-csv"}, {"reason": "tope de páginas de la corrida", "source_id": "uy-dlocal-llms"}, {"reason": "tope de páginas de la corrida", "source_id": "uy-mp-reporte-liquidaciones"}, {"reason": "tope de páginas de la corrida", "source_id": "mx-odoo-external-api"}, {"reason": "tope de páginas de la corrida", "source_id": "uy-adempiere-tecnologia"}, {"reason": "tope de páginas de la corrida", "source_id": "uy-prometeo-ayuda"}, {"reason": "tope de páginas de la corrida", "source_id": "uy-prometeo-llms"}, {"reason": "tope de páginas de la corrida", "source_id": "uy-prometeo-openapi"}, {"reason": "tope de páginas de la corrida", "source_id": "mx-fintoc-transfers"}, {"reason": "tope de páginas de la corrida", "source_id": "mx-fintoc-movements-v1"}, {"reason": "tope de páginas de la corrida", "source_id": "mx-fintoc-transfer-object"}, {"reason": "tope de páginas de la corrida", "source_id": "mx-bbva-api-market"}, {"reason": "tope de páginas de la corrida", "source_id": "mx-bbva-host-to-host"}, {"reason": "tope de páginas de la corrida", "source_id": "mx-bbva-host-to-host-faq"}, {"reason": "tope de páginas de la corrida", "source_id": "mx-bbva-swift-formatos"}, {"reason": "tope de páginas de la corrida", "source_id": "mx-banorte-cobranza"}, {"reason": "tope de páginas de la corrida", "source_id": "mx-banorte-layout-estado-cuenta"}, {"reason": "tope de páginas de la corrida", "source_id": "mx-banamex-descarga-personalizada"}, {"reason": "tope de páginas de la corrida", "source_id": "mx-banamex-convertidor"}, {"reason": "tope de páginas de la corrida", "source_id": "mx-monex-host-to-host"}, {"reason": "tope de páginas de la corrida", "source_id": "uy-citibank-pagos"}, {"reason": "tope de páginas de la corrida", "source_id": "uy-brou-formato-archivos"}, {"reason": "tope de páginas de la corrida", "source_id": "uy-bcu-informacion-contable"}, {"reason": "tope de páginas de la corrida", "source_id": "mx-contpaqi-carta-tecnica"}, {"reason": "tope de páginas de la corrida", "source_id": "mx-contpaqi-modelo-sql"}, {"reason": "tope de páginas de la corrida", "source_id": "mx-aspel-sae-base-datos"}, {"reason": "tope de páginas de la corrida", "source_id": "mx-aspel-prod-ficha"}, {"reason": "tope de páginas de la corrida", "source_id": "mx-alegra-api"}, {"reason": "tope de páginas de la corrida", "source_id": "uy-itau-formato-upload"}, {"reason": "tope de páginas de la corrida", "source_id": "uy-brou-formato-proveedores"}, {"reason": "tope de páginas de la corrida", "source_id": "mx-contpaqi-bancos-importacion"}, {"reason": "tope de páginas de la corrida", "source_id": "mx-aspel-layouts-iconet"}], "inserted_versions": 59, "extraction_by_source": {"mx-cnbv-pes": {"claims_valid": 0, "claims_received": 0, "claims_discarded": 0, "channels_discarded": 0, "channels_quote_rejected": 0, "channel_quote_reject_reasons": []}, "mx-banxico-codi": {"claims_valid": 34, "claims_received": 34, "claims_discarded": 0, "channels_discarded": 0, "channels_quote_rejected": 0, "channel_quote_reject_reasons": []}, "mx-banxico-spei": {"claims_valid": 0, "claims_received": 0, "claims_discarded": 0, "channels_discarded": 0, "channels_quote_rejected": 0, "channel_quote_reject_reasons": []}, "mx-sat-pac-lista": {"claims_valid": 0, "claims_received": 0, "claims_discarded": 0, "channels_discarded": 0, "channels_quote_rejected": 0, "channel_quote_reject_reasons": []}, "mx-banxico-cep-lotes": {"claims_valid": 0, "claims_received": 0, "claims_discarded": 0, "channels_discarded": 0, "channels_quote_rejected": 0, "channel_quote_reject_reasons": []}, "uy-bcu-registro-pagos": {"claims_valid": 11, "claims_received": 11, "claims_discarded": 0, "channels_discarded": 0, "channels_quote_rejected": 0, "channel_quote_reject_reasons": []}, "uy-openbanking-tracker": {"claims_valid": 0, "claims_received": 0, "claims_discarded": 0, "channels_discarded": 0, "channels_quote_rejected": 0, "channel_quote_reject_reasons": []}, "uy-dgi-guia-facturacion": {"claims_valid": 1, "claims_received": 1, "claims_discarded": 0, "channels_discarded": 0, "channels_quote_rejected": 0, "channel_quote_reject_reasons": []}, "uy-dlocal-payouts-uruguay": {"claims_valid": 45, "claims_received": 45, "claims_discarded": 0, "channels_discarded": 0, "channels_quote_rejected": 0, "channel_quote_reject_reasons": []}, "mx-banxico-spei-participantes": {"claims_valid": 94, "claims_received": 94, "claims_discarded": 0, "channels_discarded": 0, "channels_quote_rejected": 0, "channel_quote_reject_reasons": []}}, "sources_sin_datos_validos": ["uy-bcu-registro-pagos"]}
26	2026-11-20 18:24:57.618522+00	2026-11-20 18:24:57.752576+00	success	{"reason": "reclasificación manual", "counterparty_version_id": 237}
27	2026-11-20 18:25:06.695427+00	2026-11-20 18:25:06.749718+00	success	{"reason": "reclasificación manual", "counterparty_version_id": 238}
28	2026-11-20 18:25:17.028438+00	2026-11-20 18:25:17.16843+00	success	{"reason": "reclasificación manual", "counterparty_version_id": 239}
29	2026-11-20 18:37:24.18718+00	2026-11-20 18:37:24.726174+00	success	{"applied": 4}
30	2026-11-20 18:42:00.262068+00	2026-11-20 18:42:00.450841+00	success	{"reason": "reclasificación manual", "counterparty_version_id": 240}
31	2026-11-20 18:42:11.170118+00	2026-11-20 18:42:11.289056+00	success	{"reason": "reclasificación manual", "counterparty_version_id": 241}
32	2026-11-20 18:42:29.62744+00	2026-11-20 18:42:29.704806+00	success	{"reason": "reclasificación manual", "counterparty_version_id": 242}
33	2026-11-20 18:42:40.177041+00	2026-11-20 18:42:40.260269+00	success	{"reason": "reclasificación manual", "counterparty_version_id": 243}
34	2026-11-20 19:35:37.247182+00	2026-11-20 19:35:37.376222+00	success	{"reason": "reclasificación manual", "counterparty_version_id": 244}
\.


ALTER TABLE public.survey_runs ENABLE TRIGGER ALL;

--
-- Data for Name: change_log; Type: TABLE DATA; Schema: public; Owner: -
--

ALTER TABLE public.change_log DISABLE TRIGGER ALL;

COPY public.change_log (id, run_id, subject_type, subject_id, change_type, before, after, detected_at) FROM stdin;
1	1	counterparty	1	added	null	{"name": "ACTINVER", "tax_id": null, "subtype": "bank", "website": null}	2026-11-18 18:12:55.067153+00
2	1	counterparty	2	added	null	{"name": "AFIRME", "tax_id": null, "subtype": "bank", "website": null}	2026-11-18 18:12:55.145208+00
3	1	counterparty	3	added	null	{"name": "AZTECA", "tax_id": null, "subtype": "bank", "website": null}	2026-11-18 18:12:55.216672+00
4	1	counterparty	4	added	null	{"name": "BAJIO", "tax_id": null, "subtype": "bank", "website": null}	2026-11-18 18:12:55.286203+00
5	1	counterparty	5	added	null	{"name": "BANAMEX", "tax_id": null, "subtype": "bank", "website": null}	2026-11-18 18:12:55.368999+00
6	1	counterparty	6	added	null	{"name": "BANCO COVALTO", "tax_id": null, "subtype": "bank", "website": null}	2026-11-18 18:12:55.460244+00
7	1	counterparty	7	added	null	{"name": "BANCO S3", "tax_id": null, "subtype": "bank", "website": null}	2026-11-18 18:12:55.576959+00
8	1	counterparty	8	added	null	{"name": "BANCOPPEL", "tax_id": null, "subtype": "bank", "website": null}	2026-11-18 18:12:55.667028+00
9	1	counterparty	9	added	null	{"name": "BANCREA", "tax_id": null, "subtype": "bank", "website": null}	2026-11-18 18:12:55.759583+00
10	1	counterparty	10	added	null	{"name": "BANK OF AMERICA", "tax_id": null, "subtype": "bank", "website": null}	2026-11-18 18:12:55.858214+00
11	1	counterparty	11	added	null	{"name": "BANK OF CHINA", "tax_id": null, "subtype": "bank", "website": null}	2026-11-18 18:12:55.984811+00
12	1	counterparty	12	added	null	{"name": "BANKAOOL", "tax_id": null, "subtype": "bank", "website": null}	2026-11-18 18:12:56.110787+00
13	1	counterparty	13	added	null	{"name": "BANORTE", "tax_id": null, "subtype": "bank", "website": null}	2026-11-18 18:12:56.211439+00
14	1	counterparty	14	added	null	{"name": "BANREGIO", "tax_id": null, "subtype": "bank", "website": null}	2026-11-18 18:12:56.295105+00
15	1	counterparty	15	added	null	{"name": "BANSI", "tax_id": null, "subtype": "bank", "website": null}	2026-11-18 18:12:56.378814+00
16	1	counterparty	16	added	null	{"name": "BARCLAYS", "tax_id": null, "subtype": "bank", "website": null}	2026-11-18 18:12:56.488494+00
17	1	counterparty	17	added	null	{"name": "BBASE", "tax_id": null, "subtype": "bank", "website": null}	2026-11-18 18:12:56.563758+00
18	1	counterparty	18	added	null	{"name": "BBVA MEXICO", "tax_id": null, "subtype": "bank", "website": null}	2026-11-18 18:12:56.648795+00
19	1	counterparty	19	added	null	{"name": "BMONEX", "tax_id": null, "subtype": "bank", "website": null}	2026-11-18 18:12:56.745841+00
20	1	counterparty	20	added	null	{"name": "CITI MEXICO", "tax_id": null, "subtype": "bank", "website": null}	2026-11-18 18:12:56.824135+00
21	1	counterparty	21	added	null	{"name": "COMPARTAMOS", "tax_id": null, "subtype": "bank", "website": null}	2026-11-18 18:12:56.895719+00
22	1	counterparty	22	added	null	{"name": "CONSUBANCO", "tax_id": null, "subtype": "bank", "website": null}	2026-11-18 18:12:56.976457+00
23	1	counterparty	23	added	null	{"name": "DONDE", "tax_id": null, "subtype": "bank", "website": null}	2026-11-18 18:12:57.052325+00
24	1	counterparty	24	added	null	{"name": "HEY BANCO", "tax_id": null, "subtype": "bank", "website": null}	2026-11-18 18:12:57.129697+00
25	1	counterparty	25	added	null	{"name": "HSBC", "tax_id": null, "subtype": "bank", "website": null}	2026-11-18 18:12:57.189665+00
26	1	counterparty	26	added	null	{"name": "ICBC", "tax_id": null, "subtype": "bank", "website": null}	2026-11-18 18:12:57.26872+00
27	1	counterparty	27	added	null	{"name": "INBURSA", "tax_id": null, "subtype": "bank", "website": null}	2026-11-18 18:12:57.356405+00
28	1	counterparty	28	added	null	{"name": "INMOBILIARIO", "tax_id": null, "subtype": "bank", "website": null}	2026-11-18 18:12:57.450857+00
29	1	counterparty	29	added	null	{"name": "INTERCAM BANCO", "tax_id": null, "subtype": "bank", "website": null}	2026-11-18 18:12:57.558318+00
30	1	counterparty	30	added	null	{"name": "INVEX", "tax_id": null, "subtype": "bank", "website": null}	2026-11-18 18:12:57.638291+00
31	1	counterparty	31	added	null	{"name": "JP MORGAN", "tax_id": null, "subtype": "bank", "website": null}	2026-11-18 18:12:57.751181+00
32	1	counterparty	32	added	null	{"name": "KAPITAL", "tax_id": null, "subtype": "bank", "website": null}	2026-11-18 18:12:57.853777+00
33	1	counterparty	33	added	null	{"name": "MIFEL", "tax_id": null, "subtype": "bank", "website": null}	2026-11-18 18:12:57.937801+00
34	1	counterparty	34	added	null	{"name": "MIZUHO BANK", "tax_id": null, "subtype": "bank", "website": null}	2026-11-18 18:12:58.035283+00
35	1	counterparty	35	added	null	{"name": "MUFG", "tax_id": null, "subtype": "bank", "website": null}	2026-11-18 18:12:58.138287+00
36	1	counterparty	36	added	null	{"name": "MULTIVA BANCO", "tax_id": null, "subtype": "bank", "website": null}	2026-11-18 18:12:58.238876+00
37	1	counterparty	37	added	null	{"name": "NUBANK", "tax_id": null, "subtype": "bank", "website": null}	2026-11-18 18:12:58.322677+00
38	1	counterparty	38	added	null	{"name": "PAGATODO", "tax_id": null, "subtype": "bank", "website": null}	2026-11-18 18:12:58.418119+00
39	1	counterparty	39	added	null	{"name": "REVOLUT BANK", "tax_id": null, "subtype": "bank", "website": null}	2026-11-18 18:12:58.520524+00
40	1	counterparty	40	added	null	{"name": "SABADELL", "tax_id": null, "subtype": "bank", "website": null}	2026-11-18 18:12:58.601876+00
41	1	counterparty	41	added	null	{"name": "SANTANDER", "tax_id": null, "subtype": "bank", "website": null}	2026-11-18 18:12:59.022952+00
42	1	counterparty	42	added	null	{"name": "SCOTIABANK", "tax_id": null, "subtype": "bank", "website": null}	2026-11-18 18:12:59.220139+00
43	1	counterparty	43	added	null	{"name": "SHINHAN", "tax_id": null, "subtype": "bank", "website": null}	2026-11-18 18:13:00.194105+00
44	1	counterparty	44	added	null	{"name": "UALA", "tax_id": null, "subtype": "bank", "website": null}	2026-11-18 18:13:00.678721+00
45	1	counterparty	45	added	null	{"name": "VE POR MAS", "tax_id": null, "subtype": "bank", "website": null}	2026-11-18 18:13:00.771054+00
46	1	counterparty	46	added	null	{"name": "VOLKSWAGEN", "tax_id": null, "subtype": "bank", "website": null}	2026-11-18 18:13:00.831364+00
47	1	counterparty	47	added	null	{"name": "BABIEN", "tax_id": null, "subtype": "bank", "website": null}	2026-11-18 18:13:00.886301+00
48	1	counterparty	48	added	null	{"name": "BANCOMEXT", "tax_id": null, "subtype": "bank", "website": null}	2026-11-18 18:13:00.976507+00
49	1	counterparty	49	added	null	{"name": "BANJERCITO", "tax_id": null, "subtype": "bank", "website": null}	2026-11-18 18:13:01.024712+00
51	1	counterparty	51	added	null	{"name": "HIPOTECARIA FED", "tax_id": null, "subtype": "bank", "website": null}	2026-11-18 18:13:01.138848+00
53	1	counterparty	53	added	null	{"name": "ALBO", "tax_id": null, "subtype": "wallet", "website": null}	2026-11-18 18:13:01.25531+00
55	1	counterparty	55	added	null	{"name": "CASHI CUENTA", "tax_id": null, "subtype": "wallet", "website": null}	2026-11-18 18:13:01.469381+00
57	1	counterparty	57	added	null	{"name": "CUENCA", "tax_id": null, "subtype": "wallet", "website": null}	2026-11-18 18:13:01.649062+00
59	1	counterparty	59	added	null	{"name": "MercadoLibre, S.A. de C.V.", "tax_id": null, "subtype": "wallet", "website": null}	2026-11-18 18:13:01.758116+00
61	1	counterparty	61	added	null	{"name": "NVIO Pagos México, S.A.P.I. de C.V.", "tax_id": null, "subtype": "wallet", "website": null}	2026-11-18 18:13:01.856923+00
63	1	counterparty	63	added	null	{"name": "PayPal Payments México, S.A.P.I. de C.V.", "tax_id": null, "subtype": "wallet", "website": null}	2026-11-18 18:13:01.951062+00
65	1	counterparty	65	added	null	{"name": "Sistema de Transferencias y Pagos STP, S.A. de C.V.", "tax_id": null, "subtype": "wallet", "website": null}	2026-11-18 18:13:02.053837+00
67	1	counterparty	67	added	null	{"name": "Casa de Bolsa Finamex, S.A.B. de C.V.", "tax_id": null, "subtype": "other", "website": null}	2026-11-18 18:13:02.163241+00
69	1	counterparty	69	added	null	{"name": "Kuspit Casa de Bolsa, S.A. de C.V.", "tax_id": null, "subtype": "other", "website": null}	2026-11-18 18:13:02.263797+00
71	1	counterparty	71	added	null	{"name": "Monex Casa de Bolsa, S.A. de C.V.", "tax_id": null, "subtype": "other", "website": null}	2026-11-18 18:13:02.368983+00
73	1	counterparty	73	added	null	{"name": "Valores Mexicanos Casa de Bolsa, S.A. de C.V.", "tax_id": null, "subtype": "other", "website": null}	2026-11-18 18:13:02.494916+00
75	1	counterparty	75	added	null	{"name": "Opciones Empresariales del Noreste, S.A. de C.V., Sociedad Financiera Popular", "tax_id": null, "subtype": "fintech", "website": null}	2026-11-18 18:13:02.610916+00
77	1	counterparty	77	added	null	{"name": "Crediclub, S.A. de C.V., Sociedad Financiera Popular", "tax_id": null, "subtype": "fintech", "website": null}	2026-11-18 18:13:02.781095+00
79	1	counterparty	79	added	null	{"name": "Fondea Technologies, S.A. de C.V., Sociedad Financiera Popular", "tax_id": null, "subtype": "fintech", "website": null}	2026-11-18 18:13:02.896647+00
81	1	counterparty	81	added	null	{"name": "Libertad Servicios Financieros, S.A. de C.V., Sociedad Financiera Popular", "tax_id": null, "subtype": "fintech", "website": null}	2026-11-18 18:13:03.002175+00
83	1	counterparty	83	added	null	{"name": "FINCO PAY, S.A. de C.V.", "tax_id": null, "subtype": "fintech", "website": null}	2026-11-18 18:13:03.111843+00
85	1	counterparty	85	added	null	{"name": "Cobre Technology, S.A. de C.V.", "tax_id": null, "subtype": "fintech", "website": null}	2026-11-18 18:13:03.215761+00
87	1	counterparty	87	added	null	{"name": "Caja Popular Mexicana, S.C. de A.P. de R.L. de C.V.", "tax_id": null, "subtype": "fintech", "website": null}	2026-11-18 18:13:03.370556+00
89	1	counterparty	89	added	null	{"name": "Coopdesarrollo, S.C. de A.P. de R.L. de C.V.", "tax_id": null, "subtype": "fintech", "website": null}	2026-11-18 18:13:03.491531+00
91	1	counterparty	91	added	null	{"name": "Operadora de Pagos Móviles México, S.A. de C.V.", "tax_id": null, "subtype": "other", "website": null}	2026-11-18 18:13:03.593009+00
93	1	counterparty	93	added	null	{"name": "Fondo de Garantía y Fomento para la Agricultura, Ganadería y Avicultura", "tax_id": null, "subtype": "other", "website": null}	2026-11-18 18:13:03.708356+00
50	1	counterparty	50	added	null	{"name": "BANOBRAS", "tax_id": null, "subtype": "bank", "website": null}	2026-11-18 18:13:01.08941+00
52	1	counterparty	52	added	null	{"name": "NAFIN", "tax_id": null, "subtype": "bank", "website": null}	2026-11-18 18:13:01.194869+00
54	1	counterparty	54	added	null	{"name": "ARCUS FI", "tax_id": null, "subtype": "wallet", "website": null}	2026-11-18 18:13:01.343617+00
56	1	counterparty	56	added	null	{"name": "CLIP", "tax_id": null, "subtype": "wallet", "website": null}	2026-11-18 18:13:01.575133+00
58	1	counterparty	58	added	null	{"name": "DEP Y PAG DIG", "tax_id": null, "subtype": "wallet", "website": null}	2026-11-18 18:13:01.702756+00
60	1	counterparty	60	added	null	{"name": "MexPago Transacciones, S.A.P.I. de C.V.", "tax_id": null, "subtype": "wallet", "website": null}	2026-11-18 18:13:01.811876+00
62	1	counterparty	62	added	null	{"name": "Peibo Fintech, S.A.P.I. de C.V.", "tax_id": null, "subtype": "wallet", "website": null}	2026-11-18 18:13:01.90198+00
64	1	counterparty	64	added	null	{"name": "Compropago, S.A. de C.V.", "tax_id": null, "subtype": "wallet", "website": null}	2026-11-18 18:13:02.000836+00
66	1	counterparty	66	added	null	{"name": "Altor Casa de Bolsa, S.A. de C.V.", "tax_id": null, "subtype": "other", "website": null}	2026-11-18 18:13:02.108755+00
68	1	counterparty	68	added	null	{"name": "Grupo Bursátil Mexicano, S.A. de C.V., Casa de Bolsa", "tax_id": null, "subtype": "other", "website": null}	2026-11-18 18:13:02.216321+00
70	1	counterparty	70	added	null	{"name": "Masari Casa de Bolsa, S.A.", "tax_id": null, "subtype": "other", "website": null}	2026-11-18 18:13:02.31344+00
72	1	counterparty	72	added	null	{"name": "TRF Casa de Bolsa, S.A. de C.V.", "tax_id": null, "subtype": "other", "website": null}	2026-11-18 18:13:02.438548+00
74	1	counterparty	74	added	null	{"name": "Value, S.A. de C.V., Casa de Bolsa, Value Grupo Financiero", "tax_id": null, "subtype": "other", "website": null}	2026-11-18 18:13:02.551782+00
76	1	counterparty	76	added	null	{"name": "Solución Asea, S.A. de C.V., Sociedad Financiera Popular", "tax_id": null, "subtype": "fintech", "website": null}	2026-11-18 18:13:02.670797+00
78	1	counterparty	78	added	null	{"name": "Fincomún Servicios Financieros, S.A. de C.V., Sociedad Financiera Popular", "tax_id": null, "subtype": "fintech", "website": null}	2026-11-18 18:13:02.839488+00
80	1	counterparty	80	added	null	{"name": "KLAR TECHNOLOGIES, S.A. DE C.V., Sociedad Financiera Popular", "tax_id": null, "subtype": "fintech", "website": null}	2026-11-18 18:13:02.944718+00
82	1	counterparty	82	added	null	{"name": "Unagra, S.A. de C.V., Sociedad Financiera Popular", "tax_id": null, "subtype": "fintech", "website": null}	2026-11-18 18:13:03.05477+00
84	1	counterparty	84	added	null	{"name": "FINTOC, S.A. de C.V.", "tax_id": null, "subtype": "fintech", "website": null}	2026-11-18 18:13:03.161379+00
86	1	counterparty	86	added	null	{"name": "Transfer Directo México, S.A. de C.V.", "tax_id": null, "subtype": "fintech", "website": null}	2026-11-18 18:13:03.26996+00
88	1	counterparty	88	added	null	{"name": "Caja de Ahorro de los Telefonistas, S.C. de A.P. de R.L. de C.V.", "tax_id": null, "subtype": "fintech", "website": null}	2026-11-18 18:13:03.433417+00
90	1	counterparty	90	added	null	{"name": "Caja Popular Cristóbal Colón, S.C. de R.L. de C.V.", "tax_id": null, "subtype": "fintech", "website": null}	2026-11-18 18:13:03.544147+00
92	1	counterparty	92	added	null	{"name": "Profuturo Afore, S.A. de C.V.", "tax_id": null, "subtype": "other", "website": null}	2026-11-18 18:13:03.64792+00
94	1	counterparty	94	added	null	{"name": "Indeval, S.A. de C.V. Institución para el Depósito de Valores", "tax_id": null, "subtype": "other", "website": null}	2026-11-18 18:13:03.766143+00
95	2	counterparty	95	added	null	{"name": "Banco Bilbao Vizcaya Argentaria", "tax_id": null, "subtype": "bank", "website": null}	2026-11-18 18:13:21.620074+00
96	2	counterparty	96	added	null	{"name": "Banco de la Nación Argentina", "tax_id": null, "subtype": "bank", "website": null}	2026-11-18 18:13:21.727128+00
97	2	counterparty	97	added	null	{"name": "Banco Hipotecario del Uruguay", "tax_id": null, "subtype": "bank", "website": null}	2026-11-18 18:13:21.830508+00
98	2	counterparty	98	added	null	{"name": "Banco ITAU", "tax_id": null, "subtype": "bank", "website": null}	2026-11-18 18:13:21.930563+00
99	2	counterparty	99	added	null	{"name": "Banco Santander", "tax_id": null, "subtype": "bank", "website": null}	2026-11-18 18:13:22.030792+00
100	2	counterparty	100	added	null	{"name": "Banque Heritage", "tax_id": null, "subtype": "bank", "website": null}	2026-11-18 18:13:22.562663+00
101	2	counterparty	101	added	null	{"name": "Bapro", "tax_id": null, "subtype": "other", "website": null}	2026-11-18 18:13:22.773164+00
102	2	counterparty	102	added	null	{"name": "BROU - Banco de la República Oriental del Uruguay", "tax_id": null, "subtype": "bank", "website": null}	2026-11-18 18:13:22.988914+00
103	2	counterparty	103	added	null	{"name": "Citibank N.A. Sucursal", "tax_id": null, "subtype": "bank", "website": null}	2026-11-18 18:13:23.126777+00
104	2	counterparty	104	added	null	{"name": "HSBC Bank", "tax_id": null, "subtype": "bank", "website": null}	2026-11-18 18:13:23.24625+00
105	2	counterparty	105	added	null	{"name": "Mi Dinero", "tax_id": null, "subtype": "other", "website": null}	2026-11-18 18:13:23.360665+00
106	2	counterparty	106	added	null	{"name": "Oca Blue", "tax_id": null, "subtype": "other", "website": null}	2026-11-18 18:13:23.441803+00
107	2	counterparty	107	added	null	{"name": "Prex", "tax_id": null, "subtype": "other", "website": null}	2026-11-18 18:13:23.520126+00
108	2	counterparty	108	added	null	{"name": "Redpagos", "tax_id": null, "subtype": "other", "website": null}	2026-11-18 18:13:23.609665+00
109	2	counterparty	109	added	null	{"name": "Scotiabank", "tax_id": null, "subtype": "bank", "website": null}	2026-11-18 18:13:23.712356+00
110	2	counterparty	102	modified	{"name": "BROU - Banco de la República Oriental del Uruguay", "tax_id": null, "subtype": "bank", "website": null}	{"name": "BROU", "tax_id": null, "subtype": "bank", "website": null}	2026-11-18 18:13:23.791279+00
111	2	counterparty	97	modified	{"name": "Banco Hipotecario del Uruguay", "tax_id": null, "subtype": "bank", "website": null}	{"name": "BHU", "tax_id": null, "subtype": "bank", "website": null}	2026-11-18 18:13:23.878729+00
112	2	counterparty	98	modified	{"name": "Banco ITAU", "tax_id": null, "subtype": "bank", "website": null}	{"name": "Itau", "tax_id": null, "subtype": "bank", "website": null}	2026-11-18 18:13:23.959973+00
116	2	counterparty	110	added	null	{"name": "HSBC", "tax_id": null, "subtype": "bank", "website": null}	2026-11-18 18:13:24.312713+00
113	2	counterparty	99	modified	{"name": "Banco Santander", "tax_id": null, "subtype": "bank", "website": null}	{"name": "Santander", "tax_id": null, "subtype": "bank", "website": null}	2026-11-18 18:13:24.037773+00
114	2	counterparty	100	modified	{"name": "Banque Heritage", "tax_id": null, "subtype": "bank", "website": null}	{"name": "Heritage", "tax_id": null, "subtype": "bank", "website": null}	2026-11-18 18:13:24.144353+00
115	2	counterparty	103	modified	{"name": "Citibank N.A. Sucursal", "tax_id": null, "subtype": "bank", "website": null}	{"name": "Citibank", "tax_id": null, "subtype": "bank", "website": null}	2026-11-18 18:13:24.232023+00
117	2	counterparty	96	modified	{"name": "Banco de la Nación Argentina", "tax_id": null, "subtype": "bank", "website": null}	{"name": "Nacion", "tax_id": null, "subtype": "bank", "website": null}	2026-11-18 18:13:24.395334+00
118	2	counterparty	95	modified	{"name": "Banco Bilbao Vizcaya Argentaria", "tax_id": null, "subtype": "bank", "website": null}	{"name": "BBVA", "tax_id": null, "subtype": "bank", "website": null}	2026-11-18 18:13:24.489228+00
119	3	counterparty	102	modified	{"name": "BROU", "tax_id": null, "subtype": "bank", "website": null}	{"name": "Banco de la República Oriental del Uruguay", "tax_id": null, "subtype": "bank", "website": null}	2026-11-18 18:14:14.865879+00
120	3	counterparty	97	modified	{"name": "BHU", "tax_id": null, "subtype": "bank", "website": null}	{"name": "Banco Hipotecario del Uruguay", "tax_id": null, "subtype": "bank", "website": null}	2026-11-18 18:14:14.904083+00
121	3	counterparty	111	added	null	{"name": "Banco BANDES Uruguay S.A.", "tax_id": null, "subtype": "bank", "website": null}	2026-11-18 18:14:14.976804+00
122	3	counterparty	95	modified	{"name": "BBVA", "tax_id": null, "subtype": "bank", "website": null}	{"name": "Banco Bilbao Vizcaya Argentaria Uruguay S.A.", "tax_id": null, "subtype": "bank", "website": null}	2026-11-18 18:14:15.024744+00
123	3	counterparty	112	added	null	{"name": "Banco BTG Pactual Uruguay S.A.", "tax_id": null, "subtype": "bank", "website": null}	2026-11-18 18:14:15.127667+00
124	3	counterparty	96	modified	{"name": "Nacion", "tax_id": null, "subtype": "bank", "website": null}	{"name": "Banco de la Nación Argentina (Sucursal Uruguay)", "tax_id": null, "subtype": "bank", "website": null}	2026-11-18 18:14:15.20587+00
125	3	counterparty	98	modified	{"name": "Itau", "tax_id": null, "subtype": "bank", "website": null}	{"name": "Banco Itaú Uruguay S.A.", "tax_id": null, "subtype": "bank", "website": null}	2026-11-18 18:14:15.262236+00
126	3	counterparty	99	modified	{"name": "Santander", "tax_id": null, "subtype": "bank", "website": null}	{"name": "Banco Santander S.A.", "tax_id": null, "subtype": "bank", "website": null}	2026-11-18 18:14:15.365221+00
127	3	counterparty	100	modified	{"name": "Heritage", "tax_id": null, "subtype": "bank", "website": null}	{"name": "Banque Heritage (Uruguay) S.A.", "tax_id": null, "subtype": "bank", "website": null}	2026-11-18 18:14:15.454987+00
128	3	counterparty	103	modified	{"name": "Citibank", "tax_id": null, "subtype": "bank", "website": null}	{"name": "Citibank N.A. (Sucursal Uruguay)", "tax_id": null, "subtype": "bank", "website": null}	2026-11-18 18:14:15.564559+00
129	3	counterparty	109	modified	{"name": "Scotiabank", "tax_id": null, "subtype": "bank", "website": null}	{"name": "Scotiabank Uruguay S.A.", "tax_id": null, "subtype": "bank", "website": null}	2026-11-18 18:14:15.615509+00
130	4	counterparty	113	added	null	{"name": "Citi", "tax_id": null, "subtype": "bank", "website": null}	2026-11-18 18:16:37.284164+00
131	4	counterparty	114	added	null	{"name": "SAP", "tax_id": null, "subtype": "erp", "website": null}	2026-11-18 18:16:37.439042+00
132	5	counterparty	18	modified	{"name": "BBVA MEXICO", "tax_id": null, "subtype": "bank", "website": null}	{"name": "BBVA México", "tax_id": null, "subtype": "bank", "website": "https://www.bbva.mx"}	2026-11-18 18:32:51.040477+00
133	5	channel	1	added	null	{"notes": "Protocolos listados en la FAQ de Host to Host (SFTP, WWSS, HTTPS, FTPS), junto con enlaces MPLS o VPN.", "status": "active"}	2026-11-18 18:32:51.28788+00
134	5	counterparty	103	modified	{"name": "Citibank N.A. (Sucursal Uruguay)", "tax_id": null, "subtype": "bank", "website": null}	{"name": "Citi", "tax_id": null, "subtype": "bank", "website": null}	2026-11-18 18:33:00.161269+00
135	5	channel	2	added	null	{"notes": "transmisión automática de archivos (AFRD); protocolo no especificado; HTTPS aparece solo como uno de los métodos de seguridad", "status": "active"}	2026-11-18 18:33:00.611777+00
136	5	counterparty	40	modified	{"name": "SABADELL", "tax_id": null, "subtype": "bank", "website": null}	{"name": "Banco Sabadell, S.A., Institución de Banca Múltiple", "tax_id": null, "subtype": "bank", "website": null}	2026-11-18 18:33:09.168716+00
137	5	counterparty	115	added	null	{"name": "CONTPAQi® Contabilidad", "tax_id": null, "subtype": "accounting", "website": null}	2026-11-18 18:33:10.654375+00
138	5	counterparty	116	added	null	{"name": "CONTPAQi® Bancos", "tax_id": null, "subtype": "accounting", "website": null}	2026-11-18 18:33:11.417589+00
139	5	counterparty	117	added	null	{"name": "CONTPAQi® Nóminas", "tax_id": null, "subtype": "other", "website": null}	2026-11-18 18:33:12.663089+00
140	5	counterparty	118	added	null	{"name": "CONTPAQi® Comercial Premium", "tax_id": null, "subtype": "erp", "website": null}	2026-11-18 18:33:14.844407+00
141	5	counterparty	119	added	null	{"name": "CONTPAQi® XML en línea", "tax_id": null, "subtype": "invoicing", "website": null}	2026-11-18 18:33:18.838517+00
142	7	counterparty	113	modified	{"name": "Citi", "merged_id": 113}	{"name": "Citibank N.A. (Sucursal Uruguay)", "reason": "unificación por clave (UY, citibank)", "canonical_id": 103}	2026-11-19 14:24:16.399455+00
143	9	counterparty	120	added	null	{"name": "Aspel SAE", "tax_id": null, "subtype": "erp", "website": null}	2026-11-19 14:39:25.347966+00
144	9	channel	3	added	null	{"notes": "Integración con la base de datos de Aspel SAE (Firebird o SQL Server según el texto).", "status": "active", "proposito": "desconocido"}	2026-11-19 14:39:33.201423+00
145	9	counterparty	121	added	null	{"name": "Alegra", "tax_id": null, "subtype": "invoicing", "website": "https://app.alegra.com"}	2026-11-19 14:40:02.08711+00
146	9	channel	4	added	null	{"notes": "API de Alegra con autenticación Basic; el texto no describe extractos ni pagos.", "status": "active", "proposito": "desconocido"}	2026-11-19 14:40:02.221447+00
147	11	counterparty	122	added	null	{"name": "Banco Central del Uruguay (BCU)", "tax_id": null, "subtype": "bank", "website": null}	2026-11-19 14:51:11.186002+00
148	11	channel	5	added	null	{"notes": null, "status": "active", "proposito": "desconocido"}	2026-11-19 14:51:11.269267+00
149	11	counterparty	123	added	null	{"name": "Créditos Directos", "tax_id": null, "subtype": "other", "website": null}	2026-11-19 14:51:26.091911+00
150	11	counterparty	124	added	null	{"name": "CobrosWAP", "tax_id": null, "subtype": "other", "website": null}	2026-11-19 14:51:26.199759+00
151	18	counterparty	98	modified	{"name": "Banco Itaú Uruguay S.A.", "tax_id": null, "subtype": "bank", "website": null}	{"name": "Banco Itaú", "tax_id": null, "subtype": "bank", "website": null}	2026-11-19 19:24:52.213368+00
152	18	channel	7	added	null	{"notes": "host to host; protocolo no especificado", "status": "active", "proposito": "desconocido"}	2026-11-19 19:24:52.337362+00
153	18	counterparty	111	modified	{"name": "Banco BANDES Uruguay S.A.", "tax_id": null, "subtype": "bank", "website": null}	{"name": "Banco Bandes Uruguay S.A.", "tax_id": null, "subtype": "bank", "website": null}	2026-11-19 19:24:52.42756+00
154	18	counterparty	103	modified	{"name": "Citibank N.A. (Sucursal Uruguay)", "tax_id": null, "subtype": "bank", "website": null}	{"name": "Citibank N.A. Sucursal Uruguay", "tax_id": null, "subtype": "bank", "website": null}	2026-11-19 19:24:52.519646+00
155	18	counterparty	104	modified	{"name": "HSBC Bank", "tax_id": null, "subtype": "bank", "website": null}	{"name": "HSBC Bank (Uruguay) S.A.", "tax_id": null, "subtype": "bank", "website": null}	2026-11-19 19:24:52.640421+00
156	18	counterparty	96	modified	{"name": "Banco de la Nación Argentina (Sucursal Uruguay)", "tax_id": null, "subtype": "bank", "website": null}	{"name": "Banco de la Nación Argentina", "tax_id": null, "subtype": "bank", "website": null}	2026-11-19 19:24:52.710057+00
157	18	counterparty	125	added	null	{"name": "Banco de la República Oriental del Uruguay (BROU)", "tax_id": null, "subtype": "bank", "website": null}	2026-11-19 19:25:05.269695+00
158	18	counterparty	95	modified	{"name": "Banco Bilbao Vizcaya Argentaria Uruguay S.A.", "tax_id": null, "subtype": "bank", "website": null}	{"name": "BBVA", "tax_id": null, "subtype": "bank", "website": null}	2026-11-19 19:25:05.355584+00
159	18	counterparty	109	modified	{"name": "Scotiabank Uruguay S.A.", "tax_id": null, "subtype": "bank", "website": null}	{"name": "Scotiabank", "tax_id": null, "subtype": "bank", "website": null}	2026-11-19 19:25:05.459234+00
160	18	counterparty	100	modified	{"name": "Banque Heritage (Uruguay) S.A.", "tax_id": null, "subtype": "bank", "website": null}	{"name": "Heritage", "tax_id": null, "subtype": "bank", "website": null}	2026-11-19 19:25:05.572384+00
161	18	counterparty	99	modified	{"name": "Banco Santander S.A.", "tax_id": null, "subtype": "bank", "website": null}	{"name": "Santander", "tax_id": null, "subtype": "bank", "website": null}	2026-11-19 19:25:05.626287+00
162	18	counterparty	97	modified	{"name": "Banco Hipotecario del Uruguay", "tax_id": null, "subtype": "bank", "website": null}	{"name": "BHU", "tax_id": null, "subtype": "bank", "website": null}	2026-11-19 19:25:05.717525+00
163	18	counterparty	126	added	null	{"name": "Provincia CF BAPRO", "tax_id": null, "subtype": "bank", "website": null}	2026-11-19 19:25:05.846617+00
164	18	counterparty	98	modified	{"name": "Banco Itaú Uruguay S.A.", "tax_id": null, "subtype": "bank", "website": null}	{"name": "Itaú", "tax_id": null, "subtype": "bank", "website": null}	2026-11-19 19:25:05.925425+00
165	18	counterparty	111	modified	{"name": "Banco BANDES Uruguay S.A.", "tax_id": null, "subtype": "bank", "website": null}	{"name": "Banco Bandes Uruguay", "tax_id": null, "subtype": "bank", "website": null}	2026-11-19 19:25:06.009881+00
166	18	counterparty	103	modified	{"name": "Citibank N.A. (Sucursal Uruguay)", "tax_id": null, "subtype": "bank", "website": null}	{"name": "Citi", "tax_id": null, "subtype": "bank", "website": null}	2026-11-19 19:25:06.090831+00
167	18	counterparty	116	modified	{"name": "CONTPAQi® Bancos", "tax_id": null, "subtype": "accounting", "website": null}	{"name": "CONTPAQi Bancos®", "tax_id": null, "subtype": "other", "website": null}	2026-11-19 19:25:20.312333+00
168	18	counterparty	13	modified	{"name": "BANORTE", "tax_id": null, "subtype": "bank", "website": null}	{"name": "Banorte", "tax_id": null, "subtype": "bank", "website": null}	2026-11-19 19:25:20.402009+00
169	18	counterparty	127	added	null	{"name": "Aspel", "tax_id": null, "subtype": "other", "website": null}	2026-11-19 19:25:44.837469+00
170	18	counterparty	128	added	null	{"name": "Aspel COI", "tax_id": null, "subtype": "accounting", "website": null}	2026-11-19 19:25:44.973113+00
171	18	counterparty	129	added	null	{"name": "Aspel NOI", "tax_id": null, "subtype": "other", "website": null}	2026-11-19 19:25:45.114514+00
172	18	counterparty	130	added	null	{"name": "Aspel BANCO", "tax_id": null, "subtype": "other", "website": null}	2026-11-19 19:25:45.241164+00
173	18	counterparty	131	added	null	{"name": "Aspel CAJA", "tax_id": null, "subtype": "pos", "website": null}	2026-11-19 19:25:45.380061+00
174	18	counterparty	132	added	null	{"name": "Aspel PROD", "tax_id": null, "subtype": "other", "website": null}	2026-11-19 19:25:45.537667+00
175	18	counterparty	133	added	null	{"name": "Aspel FACTURE", "tax_id": null, "subtype": "invoicing", "website": null}	2026-11-19 19:25:45.685787+00
176	18	counterparty	134	added	null	{"name": "Aspel ADM", "tax_id": null, "subtype": "other", "website": null}	2026-11-19 19:25:45.813632+00
177	18	counterparty	135	added	null	{"name": "Aspel SIIGO Nube", "tax_id": null, "subtype": "accounting", "website": null}	2026-11-19 19:25:45.949428+00
178	18	counterparty	136	added	null	{"name": "Siigo Fiscal", "tax_id": null, "subtype": "other", "website": null}	2026-11-19 19:25:46.097547+00
179	18	counterparty	137	added	null	{"name": "BBVA México (Bancomer)", "tax_id": null, "subtype": "bank", "website": null}	2026-11-19 19:25:46.251665+00
180	19	counterparty	127	modified	{"name": "Aspel", "merged_id": 127}	{"name": "Aspel SAE", "reason": "unificación por clave (MX, aspel-siigo-nube)", "canonical_id": 120}	2026-11-19 19:46:07.270328+00
181	19	counterparty	134	modified	{"name": "Aspel ADM", "merged_id": 134}	{"name": "Aspel SAE", "reason": "unificación por clave (MX, aspel-siigo-nube)", "canonical_id": 120}	2026-11-19 19:46:07.270328+00
182	19	counterparty	130	modified	{"name": "Aspel BANCO", "merged_id": 130}	{"name": "Aspel SAE", "reason": "unificación por clave (MX, aspel-siigo-nube)", "canonical_id": 120}	2026-11-19 19:46:07.270328+00
183	19	counterparty	131	modified	{"name": "Aspel CAJA", "merged_id": 131}	{"name": "Aspel SAE", "reason": "unificación por clave (MX, aspel-siigo-nube)", "canonical_id": 120}	2026-11-19 19:46:07.270328+00
184	19	counterparty	128	modified	{"name": "Aspel COI", "merged_id": 128}	{"name": "Aspel SAE", "reason": "unificación por clave (MX, aspel-siigo-nube)", "canonical_id": 120}	2026-11-19 19:46:07.270328+00
185	19	counterparty	133	modified	{"name": "Aspel FACTURE", "merged_id": 133}	{"name": "Aspel SAE", "reason": "unificación por clave (MX, aspel-siigo-nube)", "canonical_id": 120}	2026-11-19 19:46:07.270328+00
186	19	counterparty	129	modified	{"name": "Aspel NOI", "merged_id": 129}	{"name": "Aspel SAE", "reason": "unificación por clave (MX, aspel-siigo-nube)", "canonical_id": 120}	2026-11-19 19:46:07.270328+00
187	19	counterparty	132	modified	{"name": "Aspel PROD", "merged_id": 132}	{"name": "Aspel SAE", "reason": "unificación por clave (MX, aspel-siigo-nube)", "canonical_id": 120}	2026-11-19 19:46:07.270328+00
229	25	counterparty	169	added	null	{"name": "TRANSFER", "tax_id": null, "subtype": "other", "website": null}	2026-11-20 17:53:20.537976+00
188	19	counterparty	135	modified	{"name": "Aspel SIIGO Nube", "merged_id": 135}	{"name": "Aspel SAE", "reason": "unificación por clave (MX, aspel-siigo-nube)", "canonical_id": 120}	2026-11-19 19:46:07.270328+00
189	19	counterparty	137	modified	{"name": "BBVA México (Bancomer)", "merged_id": 137}	{"name": "BBVA MEXICO", "reason": "unificación por clave (MX, bbva-bancomer)", "canonical_id": 18}	2026-11-19 19:46:07.270328+00
190	19	counterparty	125	modified	{"name": "Banco de la República Oriental del Uruguay (BROU)", "merged_id": 125}	{"name": "Banco de la República Oriental del Uruguay", "reason": "unificación por clave (UY, de-la-republica-oriental-del-brou)", "canonical_id": 102}	2026-11-19 19:46:07.270328+00
191	20	counterparty	105	modified	{"name": "Mi Dinero", "tax_id": null, "subtype": "other", "website": null}	{"name": "Mi Dinero", "nota": "reclasificación manual", "tax_id": null, "subtype": "card_processor", "website": null}	2026-11-19 20:12:20.607847+00
192	21	counterparty	106	modified	{"name": "Oca Blue", "tax_id": null, "subtype": "other", "website": null}	{"name": "Oca Blue", "nota": "reclasificación manual", "tax_id": null, "subtype": "card_processor", "website": null}	2026-11-19 20:12:21.910528+00
193	22	counterparty	107	modified	{"name": "Prex", "tax_id": null, "subtype": "other", "website": null}	{"name": "Prex", "nota": "reclasificación manual", "tax_id": null, "subtype": "card_processor", "website": null}	2026-11-19 20:12:23.700722+00
194	23	counterparty	135	modified	{"name": "Aspel SIIGO Nube", "tax_id": null, "subtype": "accounting", "website": null}	{"name": "Aspel SAE", "nota": "reclasificación manual", "tax_id": null, "subtype": "accounting", "website": null}	2026-11-19 20:12:25.148711+00
195	24	counterparty	135	modified	{"name": "Aspel SAE", "tax_id": null, "subtype": "accounting", "website": null}	{"name": "Aspel SAE", "nota": "reclasificación manual", "tax_id": null, "subtype": "erp", "website": null}	2026-11-19 20:30:11.234324+00
196	25	counterparty	138	added	null	{"name": "ABITAB", "tax_id": null, "subtype": "other", "website": null}	2026-11-20 17:52:31.94694+00
197	25	counterparty	139	added	null	{"name": "MERCADO PAGO W", "tax_id": null, "subtype": "wallet", "website": null}	2026-11-20 17:53:19.06414+00
198	25	counterparty	140	added	null	{"name": "MEXPAGO", "tax_id": null, "subtype": "wallet", "website": null}	2026-11-20 17:53:19.107283+00
199	25	counterparty	141	added	null	{"name": "NVIO", "tax_id": null, "subtype": "wallet", "website": null}	2026-11-20 17:53:19.150684+00
200	25	counterparty	142	added	null	{"name": "PEIBO", "tax_id": null, "subtype": "wallet", "website": null}	2026-11-20 17:53:19.19171+00
201	25	counterparty	143	added	null	{"name": "PPBALANCEMX", "tax_id": null, "subtype": "wallet", "website": null}	2026-11-20 17:53:19.241743+00
202	25	counterparty	144	added	null	{"name": "SPIN BY OXXO", "tax_id": null, "subtype": "wallet", "website": null}	2026-11-20 17:53:19.291782+00
203	25	counterparty	145	added	null	{"name": "STP", "tax_id": null, "subtype": "wallet", "website": null}	2026-11-20 17:53:19.340126+00
204	25	counterparty	146	added	null	{"name": "ALTOR", "tax_id": null, "subtype": "other", "website": null}	2026-11-20 17:53:19.38943+00
205	25	counterparty	147	added	null	{"name": "FINAMEX", "tax_id": null, "subtype": "other", "website": null}	2026-11-20 17:53:19.440073+00
206	25	counterparty	148	added	null	{"name": "GBM", "tax_id": null, "subtype": "other", "website": null}	2026-11-20 17:53:19.487283+00
207	25	counterparty	149	added	null	{"name": "KUSPIT", "tax_id": null, "subtype": "other", "website": null}	2026-11-20 17:53:19.538509+00
208	25	counterparty	150	added	null	{"name": "MASARI", "tax_id": null, "subtype": "other", "website": null}	2026-11-20 17:53:19.58683+00
209	25	counterparty	151	added	null	{"name": "MONEXCB", "tax_id": null, "subtype": "other", "website": null}	2026-11-20 17:53:19.634588+00
210	25	counterparty	152	added	null	{"name": "TRF", "tax_id": null, "subtype": "other", "website": null}	2026-11-20 17:53:19.678191+00
211	25	counterparty	153	added	null	{"name": "VALMEX", "tax_id": null, "subtype": "other", "website": null}	2026-11-20 17:53:19.723548+00
212	25	counterparty	154	added	null	{"name": "VALUE", "tax_id": null, "subtype": "other", "website": null}	2026-11-20 17:53:19.773337+00
213	25	counterparty	155	added	null	{"name": "ASP INTEGRA OPC", "tax_id": null, "subtype": "fintech", "website": null}	2026-11-20 17:53:19.82425+00
214	25	counterparty	156	added	null	{"name": "CREDICAPITAL", "tax_id": null, "subtype": "fintech", "website": null}	2026-11-20 17:53:19.870744+00
215	25	counterparty	157	added	null	{"name": "CREDICLUB", "tax_id": null, "subtype": "fintech", "website": null}	2026-11-20 17:53:19.924004+00
216	25	counterparty	158	added	null	{"name": "FINCOMUN", "tax_id": null, "subtype": "fintech", "website": null}	2026-11-20 17:53:19.966714+00
217	25	counterparty	159	added	null	{"name": "FONDEADORA", "tax_id": null, "subtype": "fintech", "website": null}	2026-11-20 17:53:20.016283+00
218	25	counterparty	160	added	null	{"name": "KLAR", "tax_id": null, "subtype": "fintech", "website": null}	2026-11-20 17:53:20.064517+00
219	25	counterparty	161	added	null	{"name": "LIBERTAD", "tax_id": null, "subtype": "fintech", "website": null}	2026-11-20 17:53:20.112107+00
220	25	counterparty	162	added	null	{"name": "UNAGRA", "tax_id": null, "subtype": "fintech", "website": null}	2026-11-20 17:53:20.162899+00
221	25	counterparty	83	modified	{"name": "FINCO PAY, S.A. de C.V.", "tax_id": null, "subtype": "fintech", "website": null}	{"name": "FINCO PAY", "tax_id": null, "subtype": "fintech", "website": null}	2026-11-20 17:53:20.196616+00
222	25	counterparty	84	modified	{"name": "FINTOC, S.A. de C.V.", "tax_id": null, "subtype": "fintech", "website": null}	{"name": "FINTOC", "tax_id": null, "subtype": "fintech", "website": null}	2026-11-20 17:53:20.232079+00
223	25	counterparty	163	added	null	{"name": "TESORED", "tax_id": null, "subtype": "fintech", "website": null}	2026-11-20 17:53:20.281756+00
224	25	counterparty	164	added	null	{"name": "TRANSFER DIRECT", "tax_id": null, "subtype": "fintech", "website": null}	2026-11-20 17:53:20.328272+00
225	25	counterparty	165	added	null	{"name": "CAJA POP MEXICA", "tax_id": null, "subtype": "fintech", "website": null}	2026-11-20 17:53:20.370906+00
226	25	counterparty	166	added	null	{"name": "CAJA TELEFONIST", "tax_id": null, "subtype": "fintech", "website": null}	2026-11-20 17:53:20.412214+00
227	25	counterparty	167	added	null	{"name": "COOPDESARROLLO", "tax_id": null, "subtype": "fintech", "website": null}	2026-11-20 17:53:20.455836+00
228	25	counterparty	168	added	null	{"name": "CRISTOBAL COLON", "tax_id": null, "subtype": "fintech", "website": null}	2026-11-20 17:53:20.496988+00
230	25	counterparty	170	added	null	{"name": "PROFUTURO", "tax_id": null, "subtype": "other", "website": null}	2026-11-20 17:53:20.581354+00
231	25	counterparty	171	added	null	{"name": "FONDO (FIRA)", "tax_id": null, "subtype": "other", "website": null}	2026-11-20 17:53:20.628707+00
232	25	counterparty	172	added	null	{"name": "INDEVAL", "tax_id": null, "subtype": "other", "website": null}	2026-11-20 17:53:20.677644+00
233	25	counterparty	44	modified	{"name": "UALA", "tax_id": null, "subtype": "bank", "website": null}	{"name": "UALÁ", "tax_id": null, "subtype": "fintech", "website": null}	2026-11-20 17:53:36.580425+00
234	25	counterparty	53	modified	{"name": "ALBO", "tax_id": null, "subtype": "wallet", "website": null}	{"name": "ALBO", "tax_id": null, "subtype": "other", "website": null}	2026-11-20 17:53:36.707025+00
235	25	counterparty	47	modified	{"name": "BABIEN", "tax_id": null, "subtype": "bank", "website": null}	{"name": "BABIEN", "tax_id": null, "subtype": "other", "website": null}	2026-11-20 17:53:36.853527+00
236	25	counterparty	137	modified	{"name": "BBVA MEXICO", "tax_id": null, "subtype": "bank", "website": null}	{"name": "BBVA MÉXICO", "tax_id": null, "subtype": "bank", "website": null}	2026-11-20 17:53:37.140962+00
237	25	counterparty	173	added	null	{"name": "INTERCAM", "tax_id": null, "subtype": "bank", "website": null}	2026-11-20 17:53:37.415358+00
238	25	counterparty	45	modified	{"name": "VE POR MAS", "tax_id": null, "subtype": "bank", "website": null}	{"name": "VE POR MÁS", "tax_id": null, "subtype": "bank", "website": null}	2026-11-20 17:53:37.683216+00
239	25	counterparty	145	modified	{"name": "STP", "tax_id": null, "subtype": "wallet", "website": null}	{"name": "STP", "tax_id": null, "subtype": "other", "website": null}	2026-11-20 17:53:37.786759+00
240	25	counterparty	95	modified	{"name": "Banco Bilbao Vizcaya Argentaria Uruguay S.A.", "tax_id": null, "subtype": "bank", "website": null}	{"name": "Banco Bilbao Vizcaya Argentaria", "tax_id": null, "subtype": "bank", "website": null}	2026-11-20 17:54:44.664124+00
241	25	counterparty	96	modified	{"name": "Banco de la Nación Argentina (Sucursal Uruguay)", "tax_id": null, "subtype": "bank", "website": null}	{"name": "Banco de la Nación Argentina", "tax_id": null, "subtype": "bank", "website": null}	2026-11-20 17:54:44.764818+00
242	25	counterparty	98	modified	{"name": "Banco Itaú Uruguay S.A.", "tax_id": null, "subtype": "bank", "website": null}	{"name": "Itaú", "tax_id": null, "subtype": "bank", "website": null}	2026-11-20 17:54:44.892162+00
243	25	counterparty	99	modified	{"name": "Banco Santander S.A.", "tax_id": null, "subtype": "bank", "website": null}	{"name": "Banco Santander", "tax_id": null, "subtype": "bank", "website": null}	2026-11-20 17:54:44.971329+00
244	25	counterparty	100	modified	{"name": "Banque Heritage (Uruguay) S.A.", "tax_id": null, "subtype": "bank", "website": null}	{"name": "Banque Heritage", "tax_id": null, "subtype": "bank", "website": null}	2026-11-20 17:54:45.062815+00
245	25	counterparty	101	modified	{"name": "Bapro", "tax_id": null, "subtype": "other", "website": null}	{"name": "Bapro", "tax_id": null, "subtype": "bank", "website": null}	2026-11-20 17:54:45.158531+00
246	25	counterparty	125	modified	{"name": "Banco de la República Oriental del Uruguay", "tax_id": null, "subtype": "bank", "website": null}	{"name": "Banco de la República Oriental del Uruguay (BROU)", "tax_id": null, "subtype": "bank", "website": null}	2026-11-20 17:54:45.252118+00
247	25	counterparty	103	modified	{"name": "Citibank N.A. (Sucursal Uruguay)", "tax_id": null, "subtype": "bank", "website": null}	{"name": "Citibank N.A. Sucursal", "tax_id": null, "subtype": "bank", "website": null}	2026-11-20 17:54:45.571499+00
248	25	counterparty	105	modified	{"name": "Mi Dinero", "tax_id": null, "subtype": "card_processor", "website": null}	{"name": "Mi Dinero", "tax_id": null, "subtype": "wallet", "website": null}	2026-11-20 17:54:45.74807+00
249	25	counterparty	106	modified	{"name": "Oca Blue", "tax_id": null, "subtype": "card_processor", "website": null}	{"name": "OCA Blue", "tax_id": null, "subtype": "other", "website": null}	2026-11-20 17:54:45.821151+00
250	25	counterparty	107	modified	{"name": "Prex", "tax_id": null, "subtype": "card_processor", "website": null}	{"name": "Prex", "tax_id": null, "subtype": "wallet", "website": null}	2026-11-20 17:54:45.891969+00
251	25	counterparty	109	modified	{"name": "Scotiabank Uruguay S.A.", "tax_id": null, "subtype": "bank", "website": null}	{"name": "Scotiabank", "tax_id": null, "subtype": "bank", "website": null}	2026-11-20 17:54:46.016959+00
252	25	counterparty	98	modified	{"name": "Banco Itaú Uruguay S.A.", "tax_id": null, "subtype": "bank", "website": null}	{"name": "Banco ITAU", "tax_id": null, "subtype": "bank", "website": null}	2026-11-20 17:54:46.090348+00
253	25	counterparty	125	modified	{"name": "Banco de la República Oriental del Uruguay", "tax_id": null, "subtype": "bank", "website": null}	{"name": "BROU - Banco de la República Oriental del Uruguay", "tax_id": null, "subtype": "bank", "website": null}	2026-11-20 17:54:46.22288+00
254	25	counterparty	104	modified	{"name": "HSBC Bank (Uruguay) S.A.", "tax_id": null, "subtype": "bank", "website": null}	{"name": "HSBC Bank", "tax_id": null, "subtype": "bank", "website": null}	2026-11-20 17:54:46.279139+00
255	26	counterparty	105	modified	{"name": "Mi Dinero", "tax_id": null, "subtype": "wallet", "website": null}	{"name": "Mi Dinero", "nota": "reclasificación manual", "tax_id": null, "subtype": "card_processor", "website": null}	2026-11-20 18:24:57.7398+00
256	27	counterparty	106	modified	{"name": "OCA Blue", "tax_id": null, "subtype": "other", "website": null}	{"name": "OCA Blue", "nota": "reclasificación manual", "tax_id": null, "subtype": "card_processor", "website": null}	2026-11-20 18:25:06.740904+00
257	28	counterparty	107	modified	{"name": "Prex", "tax_id": null, "subtype": "wallet", "website": null}	{"name": "Prex", "nota": "reclasificación manual", "tax_id": null, "subtype": "card_processor", "website": null}	2026-11-20 18:25:17.143727+00
258	29	counterparty	151	modified	{"name": "MONEXCB", "merged_id": 151}	{"name": "Monex Casa de Bolsa, S.A. de C.V.", "reason": "unificación por clave (MX, monex-casa-de-bolsa)", "canonical_id": 71}	2026-11-20 18:37:24.312637+00
259	29	counterparty	65	modified	{"name": "Sistema de Transferencias y Pagos STP, S.A. de C.V.", "merged_id": 65}	{"name": "STP", "reason": "unificación por clave (MX, sistema-de-transferencias-y-pagos-stp)", "canonical_id": 145}	2026-11-20 18:37:24.312637+00
260	29	counterparty	164	modified	{"name": "TRANSFER DIRECT", "merged_id": 164}	{"name": "Transfer Directo México, S.A. de C.V.", "reason": "unificación por clave (MX, transfer-directo)", "canonical_id": 86}	2026-11-20 18:37:24.312637+00
261	29	counterparty	152	modified	{"name": "TRF", "merged_id": 152}	{"name": "TRF Casa de Bolsa, S.A. de C.V.", "reason": "unificación por clave (MX, trf-casa-de-bolsa)", "canonical_id": 72}	2026-11-20 18:37:24.312637+00
262	30	counterparty	71	modified	{"name": "MONEXCB", "tax_id": null, "subtype": "other", "website": null}	{"name": "Monex Casa de Bolsa, S.A. de C.V.", "nota": "reclasificación manual", "tax_id": null, "subtype": "other", "website": null}	2026-11-20 18:42:00.441633+00
263	31	counterparty	72	modified	{"name": "TRF", "tax_id": null, "subtype": "other", "website": null}	{"name": "TRF Casa de Bolsa, S.A. de C.V.", "nota": "reclasificación manual", "tax_id": null, "subtype": "other", "website": null}	2026-11-20 18:42:11.277785+00
264	32	counterparty	86	modified	{"name": "TRANSFER DIRECT", "tax_id": null, "subtype": "fintech", "website": null}	{"name": "Transfer Directo México, S.A. de C.V.", "nota": "reclasificación manual", "tax_id": null, "subtype": "fintech", "website": null}	2026-11-20 18:42:29.694834+00
265	33	counterparty	145	modified	{"name": "STP", "tax_id": null, "subtype": "wallet", "website": null}	{"name": "Sistema de Transferencias y Pagos STP, S.A. de C.V.", "nota": "reclasificación manual", "tax_id": null, "subtype": "wallet", "website": null}	2026-11-20 18:42:40.251643+00
266	34	counterparty	84	modified	{"name": "FINTOC", "tax_id": null, "subtype": "fintech", "website": null}	{"name": "FINTOC, S.A. de C.V.", "nota": "reclasificación manual", "tax_id": null, "subtype": "fintech", "website": null}	2026-11-20 19:35:37.364445+00
\.


ALTER TABLE public.change_log ENABLE TRIGGER ALL;

--
-- Data for Name: counterparties; Type: TABLE DATA; Schema: public; Owner: -
--

ALTER TABLE public.counterparties DISABLE TRIGGER ALL;

COPY public.counterparties (id, slug, country, kind) FROM stdin;
1	actinver	MX	financial
2	afirme	MX	financial
3	azteca	MX	financial
4	bajio	MX	financial
5	banamex	MX	financial
6	covalto	MX	financial
7	s3	MX	financial
8	bancoppel	MX	financial
9	bancrea	MX	financial
10	bank-of-america	MX	financial
11	bank-of-china	MX	financial
12	bankaool	MX	financial
13	banorte	MX	financial
14	banregio	MX	financial
15	bansi	MX	financial
16	barclays	MX	financial
17	bbase	MX	financial
18	bbva	MX	financial
19	bmonex	MX	financial
20	citi	MX	financial
21	compartamos	MX	financial
22	consubanco	MX	financial
23	donde	MX	financial
24	hey-banco	MX	financial
25	hsbc	MX	financial
26	icbc	MX	financial
27	inbursa	MX	financial
28	inmobiliario	MX	financial
29	intercam-banco	MX	financial
30	invex	MX	financial
31	jp-morgan	MX	financial
32	kapital	MX	financial
33	mifel	MX	financial
34	mizuho-bank	MX	financial
35	mufg	MX	financial
36	multiva-banco	MX	financial
37	nubank	MX	financial
38	pagatodo	MX	financial
39	revolut-bank	MX	financial
40	sabadell	MX	financial
41	santander	MX	financial
42	scotiabank	MX	financial
43	shinhan	MX	financial
44	uala	MX	financial
45	ve-por-mas	MX	financial
46	volkswagen	MX	financial
47	babien	MX	financial
48	bancomext	MX	financial
49	banjercito	MX	financial
50	banobras	MX	financial
51	hipotecaria-fed	MX	financial
52	nafin	MX	financial
53	albo	MX	financial
54	arcus-fi	MX	financial
55	cashi-cuenta	MX	financial
56	clip	MX	financial
57	cuenca	MX	financial
58	dep-y-pag-dig	MX	financial
59	mercadolibre	MX	financial
60	mexpago-transacciones	MX	financial
61	nvio-pagos	MX	financial
62	peibo-fintech	MX	financial
63	paypal-payments	MX	financial
64	compropago	MX	financial
65	sistema-de-transferencias-y-pagos-stp	MX	financial
66	altor-casa-de-bolsa	MX	financial
67	casa-de-bolsa-finamex-b-de-c-v	MX	financial
68	grupo-bursatil-mexicano-casa-de-bolsa	MX	financial
69	kuspit-casa-de-bolsa	MX	financial
70	masari-casa-de-bolsa	MX	financial
71	monex-casa-de-bolsa	MX	financial
72	trf-casa-de-bolsa	MX	financial
73	valores-mexicanos-casa-de-bolsa	MX	financial
74	value-casa-de-bolsa-value	MX	financial
75	opciones-empresariales-del-noreste-sociedad-financiera-popular	MX	financial
76	solucion-asea-sociedad-financiera-popular	MX	financial
77	crediclub-sociedad-financiera-popular	MX	financial
78	fincomun-servicios-financieros-sociedad-financiera-popular	MX	financial
79	fondea-technologies-sociedad-financiera-popular	MX	financial
80	klar-technologies-sociedad-financiera-popular	MX	financial
81	libertad-servicios-financieros-sociedad-financiera-popular	MX	financial
82	unagra-sociedad-financiera-popular	MX	financial
83	finco-pay	MX	financial
84	fintoc	MX	financial
85	cobre-technology	MX	financial
86	transfer-directo	MX	financial
87	caja-popular-mexicana-s-c-de-a-p-de-r-l-de-c-v	MX	financial
88	caja-de-ahorro-de-los-telefonistas-s-c-de-a-p-de-r-l-de-c-v	MX	financial
89	coopdesarrollo-s-c-de-a-p-de-r-l-de-c-v	MX	financial
90	caja-popular-cristobal-colon-s-c-de-r-l-de-c-v	MX	financial
91	operadora-de-pagos-moviles	MX	financial
92	profuturo-afore	MX	financial
93	fondo-de-garantia-y-fomento-para-la-agricultura-ganaderia-y-avicultura	MX	financial
94	indeval-institucion-para-el-deposito-de-valores	MX	financial
95	bilbao-vizcaya-argentaria	UY	financial
96	de-la-nacion-argentina	UY	financial
97	hipotecario-del	UY	financial
98	itau	UY	financial
99	santander	UY	financial
100	heritage	UY	financial
101	bapro	UY	financial
102	de-la-republica-oriental-del	UY	financial
103	citibank	UY	financial
104	hsbc-bank	UY	financial
105	mi-dinero	UY	financial
106	oca-blue	UY	financial
107	prex	UY	financial
108	redpagos	UY	financial
109	scotiabank	UY	financial
110	hsbc	UY	financial
111	bandes	UY	financial
112	btg-pactual	UY	financial
113	citi	UY	financial
114	sap	UY	management_system
115	contpaqi-contabilidad	MX	management_system
116	contpaqi-bancos	MX	management_system
117	contpaqi-nominas	MX	management_system
118	contpaqi-comercial-premium	MX	management_system
119	contpaqi-xml-en-linea	MX	management_system
120	aspel-sae	MX	management_system
121	alegra	MX	management_system
122	central-del-bcu	UY	financial
123	creditos-directos	UY	financial
124	cobroswap	UY	financial
125	de-la-republica-oriental-del-brou	UY	financial
126	provincia-cf-bapro	UY	financial
127	aspel	MX	management_system
128	aspel-coi	MX	management_system
129	aspel-noi	MX	management_system
130	aspel-banco	MX	management_system
131	aspel-caja	MX	management_system
132	aspel-prod	MX	management_system
133	aspel-facture	MX	management_system
134	aspel-adm	MX	management_system
135	aspel-siigo-nube	MX	management_system
136	siigo-fiscal	MX	management_system
137	bbva-bancomer	MX	financial
138	abitab	UY	financial
139	mercado-pago-w	MX	financial
140	mexpago	MX	financial
141	nvio	MX	financial
142	peibo	MX	financial
143	ppbalancemx	MX	financial
144	spin-by-oxxo	MX	financial
145	stp	MX	financial
146	altor	MX	financial
147	finamex	MX	financial
148	gbm	MX	financial
149	kuspit	MX	financial
150	masari	MX	financial
151	monexcb	MX	financial
152	trf	MX	financial
153	valmex	MX	financial
154	value	MX	financial
155	asp-integra-opc	MX	financial
156	credicapital	MX	financial
157	crediclub	MX	financial
158	fincomun	MX	financial
159	fondeadora	MX	financial
160	klar	MX	financial
161	libertad	MX	financial
162	unagra	MX	financial
163	tesored	MX	financial
164	transfer-direct	MX	financial
165	caja-pop-mexica	MX	financial
166	caja-telefonist	MX	financial
167	coopdesarrollo	MX	financial
168	cristobal-colon	MX	financial
169	transfer	MX	financial
170	profuturo	MX	financial
171	fondo-fira	MX	financial
172	indeval	MX	financial
173	intercam	MX	financial
\.


ALTER TABLE public.counterparties ENABLE TRIGGER ALL;

--
-- Data for Name: channels; Type: TABLE DATA; Schema: public; Owner: -
--

ALTER TABLE public.channels DISABLE TRIGGER ALL;

COPY public.channels (id, counterparty_id, type) FROM stdin;
1	18	sftp
2	103	sftp
3	120	db
4	121	api
5	122	email
6	84	api
7	98	sftp
\.


ALTER TABLE public.channels ENABLE TRIGGER ALL;

--
-- Data for Name: channel_versions; Type: TABLE DATA; Schema: public; Owner: -
--

ALTER TABLE public.channel_versions DISABLE TRIGGER ALL;

COPY public.channel_versions (id, channel_id, run_id, status, details, verified_at) FROM stdin;
1	1	5	active	{"notes": "Protocolos listados en la FAQ de Host to Host (SFTP, WWSS, HTTPS, FTPS), junto con enlaces MPLS o VPN."}	2026-11-18 18:32:51.225056+00
2	2	5	active	{"notes": "transmisión automática de archivos (AFRD); protocolo no especificado; HTTPS aparece solo como uno de los métodos de seguridad"}	2026-11-18 18:33:00.522528+00
3	3	9	active	{"notes": "Integración con la base de datos de Aspel SAE (Firebird o SQL Server según el texto).", "proposito": "desconocido"}	2026-11-19 14:39:33.14614+00
4	4	9	active	{"notes": "API de Alegra con autenticación Basic; el texto no describe extractos ni pagos.", "proposito": "desconocido"}	2026-11-19 14:40:02.154987+00
5	5	11	active	{"notes": null, "proposito": "desconocido"}	2026-11-19 14:51:11.23341+00
6	6	16	active	{"notes": "registrado a partir de la especificación API", "proposito": "extractos"}	2026-11-19 17:41:44.371487+00
7	7	18	active	{"notes": "host to host; protocolo no especificado", "proposito": "desconocido"}	2026-11-19 19:24:52.286937+00
8	7	18	active	{"notes": "carga de archivos de ancho fijo por el portal Itau Link, protocolo no especificado, no es SFTP documentado", "proposito": "pagos"}	2026-11-19 19:35:20.005151+00
\.


ALTER TABLE public.channel_versions ENABLE TRIGGER ALL;

--
-- Data for Name: counterparty_aliases; Type: TABLE DATA; Schema: public; Owner: -
--

ALTER TABLE public.counterparty_aliases DISABLE TRIGGER ALL;

COPY public.counterparty_aliases (id, counterparty_id, alias, alias_normalizado, source_url, run_id, valid_at) FROM stdin;
1	1	ACTINVER	actinver	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	1	2026-11-18 18:12:54.998229+00
2	2	AFIRME	afirme	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	1	2026-11-18 18:12:55.102509+00
3	3	AZTECA	azteca	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	1	2026-11-18 18:12:55.185425+00
4	4	BAJIO	bajio	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	1	2026-11-18 18:12:55.251307+00
5	5	BANAMEX	banamex	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	1	2026-11-18 18:12:55.332333+00
6	6	BANCO COVALTO	covalto	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	1	2026-11-18 18:12:55.41238+00
7	7	BANCO S3	s3	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	1	2026-11-18 18:12:55.53179+00
8	8	BANCOPPEL	bancoppel	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	1	2026-11-18 18:12:55.626507+00
9	9	BANCREA	bancrea	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	1	2026-11-18 18:12:55.711325+00
10	10	BANK OF AMERICA	bank of america	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	1	2026-11-18 18:12:55.810229+00
11	11	BANK OF CHINA	bank of china	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	1	2026-11-18 18:12:55.911703+00
12	12	BANKAOOL	bankaool	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	1	2026-11-18 18:12:56.056207+00
13	13	BANORTE	banorte	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	1	2026-11-18 18:12:56.170547+00
14	14	BANREGIO	banregio	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	1	2026-11-18 18:12:56.257469+00
15	15	BANSI	bansi	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	1	2026-11-18 18:12:56.341467+00
16	16	BARCLAYS	barclays	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	1	2026-11-18 18:12:56.423566+00
17	17	BBASE	bbase	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	1	2026-11-18 18:12:56.529772+00
18	18	BBVA MEXICO	bbva	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	1	2026-11-18 18:12:56.613242+00
19	19	BMONEX	bmonex	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	1	2026-11-18 18:12:56.710661+00
20	20	CITI MEXICO	citi	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	1	2026-11-18 18:12:56.795951+00
21	21	COMPARTAMOS	compartamos	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	1	2026-11-18 18:12:56.866153+00
22	22	CONSUBANCO	consubanco	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	1	2026-11-18 18:12:56.942358+00
23	23	DONDE	donde	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	1	2026-11-18 18:12:57.01483+00
24	24	HEY BANCO	hey banco	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	1	2026-11-18 18:12:57.089499+00
25	25	HSBC	hsbc	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	1	2026-11-18 18:12:57.164307+00
26	26	ICBC	icbc	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	1	2026-11-18 18:12:57.233953+00
27	27	INBURSA	inbursa	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	1	2026-11-18 18:12:57.320603+00
28	28	INMOBILIARIO	inmobiliario	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	1	2026-11-18 18:12:57.396421+00
29	29	INTERCAM BANCO	intercam banco	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	1	2026-11-18 18:12:57.513669+00
30	30	INVEX	invex	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	1	2026-11-18 18:12:57.596561+00
31	31	JP MORGAN	jp morgan	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	1	2026-11-18 18:12:57.69419+00
32	32	KAPITAL	kapital	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	1	2026-11-18 18:12:57.800457+00
33	33	MIFEL	mifel	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	1	2026-11-18 18:12:57.895765+00
34	34	MIZUHO BANK	mizuho bank	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	1	2026-11-18 18:12:57.996867+00
35	35	MUFG	mufg	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	1	2026-11-18 18:12:58.080214+00
36	36	MULTIVA BANCO	multiva banco	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	1	2026-11-18 18:12:58.198414+00
37	37	NUBANK	nubank	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	1	2026-11-18 18:12:58.291708+00
38	38	PAGATODO	pagatodo	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	1	2026-11-18 18:12:58.378388+00
39	39	REVOLUT BANK	revolut bank	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	1	2026-11-18 18:12:58.469459+00
40	40	SABADELL	sabadell	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	1	2026-11-18 18:12:58.564797+00
41	41	SANTANDER	santander	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	1	2026-11-18 18:12:58.924263+00
42	42	SCOTIABANK	scotiabank	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	1	2026-11-18 18:12:59.128096+00
43	43	SHINHAN	shinhan	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	1	2026-11-18 18:12:59.769662+00
44	44	UALA	uala	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	1	2026-11-18 18:13:00.612523+00
45	45	VE POR MAS	ve por mas	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	1	2026-11-18 18:13:00.743348+00
46	46	VOLKSWAGEN	volkswagen	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	1	2026-11-18 18:13:00.80525+00
47	47	BABIEN	babien	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	1	2026-11-18 18:13:00.861096+00
48	48	BANCOMEXT	bancomext	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	1	2026-11-18 18:13:00.939069+00
49	49	BANJERCITO	banjercito	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	1	2026-11-18 18:13:01.003151+00
51	51	HIPOTECARIA FED	hipotecaria fed	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	1	2026-11-18 18:13:01.117765+00
53	53	ALBO	albo	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	1	2026-11-18 18:13:01.225065+00
55	55	CASHI CUENTA	cashi cuenta	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	1	2026-11-18 18:13:01.417224+00
57	57	CUENCA	cuenca	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	1	2026-11-18 18:13:01.618943+00
59	59	MercadoLibre, S.A. de C.V.	mercadolibre	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	1	2026-11-18 18:13:01.734717+00
61	61	NVIO Pagos México, S.A.P.I. de C.V.	nvio pagos	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	1	2026-11-18 18:13:01.836201+00
63	63	PayPal Payments México, S.A.P.I. de C.V.	paypal payments	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	1	2026-11-18 18:13:01.927196+00
65	65	Sistema de Transferencias y Pagos STP, S.A. de C.V.	sistema de transferencias y pagos stp	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	1	2026-11-18 18:13:02.031192+00
67	67	Casa de Bolsa Finamex, S.A.B. de C.V.	casa de bolsa finamex b de c v	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	1	2026-11-18 18:13:02.138985+00
69	69	Kuspit Casa de Bolsa, S.A. de C.V.	kuspit casa de bolsa	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	1	2026-11-18 18:13:02.242066+00
71	71	Monex Casa de Bolsa, S.A. de C.V.	monex casa de bolsa	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	1	2026-11-18 18:13:02.34423+00
73	73	Valores Mexicanos Casa de Bolsa, S.A. de C.V.	valores mexicanos casa de bolsa	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	1	2026-11-18 18:13:02.470569+00
75	75	Opciones Empresariales del Noreste, S.A. de C.V., Sociedad Financiera Popular	opciones empresariales del noreste sociedad financiera popular	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	1	2026-11-18 18:13:02.588669+00
77	77	Crediclub, S.A. de C.V., Sociedad Financiera Popular	crediclub sociedad financiera popular	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	1	2026-11-18 18:13:02.704434+00
79	79	Fondea Technologies, S.A. de C.V., Sociedad Financiera Popular	fondea technologies sociedad financiera popular	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	1	2026-11-18 18:13:02.870438+00
81	81	Libertad Servicios Financieros, S.A. de C.V., Sociedad Financiera Popular	libertad servicios financieros sociedad financiera popular	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	1	2026-11-18 18:13:02.981011+00
83	83	FINCO PAY, S.A. de C.V.	finco pay	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	1	2026-11-18 18:13:03.088766+00
85	85	Cobre Technology, S.A. de C.V.	cobre technology	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	1	2026-11-18 18:13:03.194683+00
87	87	Caja Popular Mexicana, S.C. de A.P. de R.L. de C.V.	caja popular mexicana s c de a p de r l de c v	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	1	2026-11-18 18:13:03.309993+00
89	89	Coopdesarrollo, S.C. de A.P. de R.L. de C.V.	coopdesarrollo s c de a p de r l de c v	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	1	2026-11-18 18:13:03.469044+00
91	91	Operadora de Pagos Móviles México, S.A. de C.V.	operadora de pagos moviles	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	1	2026-11-18 18:13:03.571903+00
93	93	Fondo de Garantía y Fomento para la Agricultura, Ganadería y Avicultura	fondo de garantia y fomento para la agricultura ganaderia y avicultura	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	1	2026-11-18 18:13:03.680213+00
50	50	BANOBRAS	banobras	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	1	2026-11-18 18:13:01.066559+00
52	52	NAFIN	nafin	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	1	2026-11-18 18:13:01.167144+00
54	54	ARCUS FI	arcus fi	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	1	2026-11-18 18:13:01.291564+00
56	56	CLIP	clip	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	1	2026-11-18 18:13:01.536654+00
58	58	DEP Y PAG DIG	dep y pag dig	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	1	2026-11-18 18:13:01.68115+00
60	60	MexPago Transacciones, S.A.P.I. de C.V.	mexpago transacciones	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	1	2026-11-18 18:13:01.78964+00
62	62	Peibo Fintech, S.A.P.I. de C.V.	peibo fintech	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	1	2026-11-18 18:13:01.881309+00
64	64	Compropago, S.A. de C.V.	compropago	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	1	2026-11-18 18:13:01.976284+00
66	66	Altor Casa de Bolsa, S.A. de C.V.	altor casa de bolsa	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	1	2026-11-18 18:13:02.086881+00
68	68	Grupo Bursátil Mexicano, S.A. de C.V., Casa de Bolsa	grupo bursatil mexicano casa de bolsa	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	1	2026-11-18 18:13:02.195527+00
70	70	Masari Casa de Bolsa, S.A.	masari casa de bolsa	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	1	2026-11-18 18:13:02.288546+00
72	72	TRF Casa de Bolsa, S.A. de C.V.	trf casa de bolsa	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	1	2026-11-18 18:13:02.405252+00
74	74	Value, S.A. de C.V., Casa de Bolsa, Value Grupo Financiero	value casa de bolsa value	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	1	2026-11-18 18:13:02.529488+00
76	76	Solución Asea, S.A. de C.V., Sociedad Financiera Popular	solucion asea sociedad financiera popular	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	1	2026-11-18 18:13:02.644366+00
78	78	Fincomún Servicios Financieros, S.A. de C.V., Sociedad Financiera Popular	fincomun servicios financieros sociedad financiera popular	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	1	2026-11-18 18:13:02.810732+00
80	80	KLAR TECHNOLOGIES, S.A. DE C.V., Sociedad Financiera Popular	klar technologies sociedad financiera popular	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	1	2026-11-18 18:13:02.923196+00
82	82	Unagra, S.A. de C.V., Sociedad Financiera Popular	unagra sociedad financiera popular	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	1	2026-11-18 18:13:03.032225+00
84	84	FINTOC, S.A. de C.V.	fintoc	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	1	2026-11-18 18:13:03.140008+00
86	86	Transfer Directo México, S.A. de C.V.	transfer directo	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	1	2026-11-18 18:13:03.243881+00
88	88	Caja de Ahorro de los Telefonistas, S.C. de A.P. de R.L. de C.V.	caja de ahorro de los telefonistas s c de a p de r l de c v	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	1	2026-11-18 18:13:03.400196+00
90	90	Caja Popular Cristóbal Colón, S.C. de R.L. de C.V.	caja popular cristobal colon s c de r l de c v	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	1	2026-11-18 18:13:03.52041+00
92	92	Profuturo Afore, S.A. de C.V.	profuturo afore	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	1	2026-11-18 18:13:03.626363+00
94	94	Indeval, S.A. de C.V. Institución para el Depósito de Valores	indeval institucion para el deposito de valores	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	1	2026-11-18 18:13:03.746273+00
95	95	Banco Bilbao Vizcaya Argentaria	bilbao vizcaya argentaria	https://docs.dlocal.com/docs/uruguay-payouts-v3	2	2026-11-18 18:13:21.5792+00
96	96	Banco de la Nación Argentina	de la nacion argentina	https://docs.dlocal.com/docs/uruguay-payouts-v3	2	2026-11-18 18:13:21.698664+00
97	97	Banco Hipotecario del Uruguay	hipotecario del	https://docs.dlocal.com/docs/uruguay-payouts-v3	2	2026-11-18 18:13:21.804071+00
98	98	Banco ITAU	itau	https://docs.dlocal.com/docs/uruguay-payouts-v3	2	2026-11-18 18:13:21.891916+00
99	99	Banco Santander	santander	https://docs.dlocal.com/docs/uruguay-payouts-v3	2	2026-11-18 18:13:21.995059+00
100	100	Banque Heritage	heritage	https://docs.dlocal.com/docs/uruguay-payouts-v3	2	2026-11-18 18:13:22.433116+00
101	101	Bapro	bapro	https://docs.dlocal.com/docs/uruguay-payouts-v3	2	2026-11-18 18:13:22.695811+00
102	102	BROU - Banco de la República Oriental del Uruguay	brou banco de la republica oriental del	https://docs.dlocal.com/docs/uruguay-payouts-v3	2	2026-11-18 18:13:22.913913+00
103	102	BROU	brou	https://docs.dlocal.com/docs/uruguay-payouts-v3	2	2026-11-18 18:13:22.923751+00
104	102	Banco de la República Oriental del Uruguay	de la republica oriental del	https://docs.dlocal.com/docs/uruguay-payouts-v3	2	2026-11-18 18:13:22.93495+00
105	103	Citibank N.A. Sucursal	citibank	https://docs.dlocal.com/docs/uruguay-payouts-v3	2	2026-11-18 18:13:23.080559+00
106	104	HSBC Bank	hsbc bank	https://docs.dlocal.com/docs/uruguay-payouts-v3	2	2026-11-18 18:13:23.21208+00
107	105	Mi Dinero	mi dinero	https://docs.dlocal.com/docs/uruguay-payouts-v3	2	2026-11-18 18:13:23.332645+00
108	106	Oca Blue	oca blue	https://docs.dlocal.com/docs/uruguay-payouts-v3	2	2026-11-18 18:13:23.411061+00
109	107	Prex	prex	https://docs.dlocal.com/docs/uruguay-payouts-v3	2	2026-11-18 18:13:23.49418+00
110	108	Redpagos	redpagos	https://docs.dlocal.com/docs/uruguay-payouts-v3	2	2026-11-18 18:13:23.584414+00
111	109	Scotiabank	scotiabank	https://docs.dlocal.com/docs/uruguay-payouts-v3	2	2026-11-18 18:13:23.680318+00
113	97	BHU	bhu	https://docs.dlocal.com/docs/uruguay-payouts-v3	2	2026-11-18 18:13:23.848864+00
118	110	HSBC	hsbc	https://docs.dlocal.com/docs/uruguay-payouts-v3	2	2026-11-18 18:13:24.290669+00
119	96	Nacion	nacion	https://docs.dlocal.com/docs/uruguay-payouts-v3	2	2026-11-18 18:13:24.362354+00
120	95	BBVA	bbva	https://docs.dlocal.com/docs/uruguay-payouts-v3	2	2026-11-18 18:13:24.449622+00
123	111	Banco BANDES Uruguay S.A.	bandes	https://www.bcu.gub.uy/Servicios-Financieros-SSF/Paginas/bancos_Instituciones_Lst.aspx	3	2026-11-18 18:14:14.938893+00
125	112	Banco BTG Pactual Uruguay S.A.	btg pactual	https://www.bcu.gub.uy/Servicios-Financieros-SSF/Paginas/bancos_Instituciones_Lst.aspx	3	2026-11-18 18:14:15.06815+00
132	113	Citi	citi	https://www.citibank.com/icg/sa/latam/uruguay/cash-management/assets/docs/pagos.pdf	4	2026-11-18 18:16:37.183723+00
133	114	SAP	sap	https://www.citibank.com/icg/sa/latam/uruguay/cash-management/assets/docs/pagos.pdf	4	2026-11-18 18:16:37.358292+00
135	103	Citi	citi	https://www.citibank.com/icg/sa/latam/uruguay/cash-management/assets/docs/pagos.pdf	5	2026-11-18 18:32:59.680686+00
137	115	CONTPAQi® Contabilidad	contpaqi contabilidad	https://conocimiento.blob.core.windows.net/conocimiento/2019/APPS/Componentes/CartasTecnicas/Carta_Tecnica_Componentes_501.pdf	5	2026-11-18 18:33:10.036408+00
138	116	CONTPAQi® Bancos	contpaqi bancos	https://conocimiento.blob.core.windows.net/conocimiento/2019/APPS/Componentes/CartasTecnicas/Carta_Tecnica_Componentes_501.pdf	5	2026-11-18 18:33:10.976542+00
139	117	CONTPAQi® Nóminas	contpaqi nominas	https://conocimiento.blob.core.windows.net/conocimiento/2019/APPS/Componentes/CartasTecnicas/Carta_Tecnica_Componentes_501.pdf	5	2026-11-18 18:33:12.043041+00
140	118	CONTPAQi® Comercial Premium	contpaqi comercial premium	https://conocimiento.blob.core.windows.net/conocimiento/2019/APPS/Componentes/CartasTecnicas/Carta_Tecnica_Componentes_501.pdf	5	2026-11-18 18:33:13.951231+00
141	119	CONTPAQi® XML en línea	contpaqi xml en linea	https://conocimiento.blob.core.windows.net/conocimiento/2019/APPS/Componentes/CartasTecnicas/Carta_Tecnica_Componentes_501.pdf	5	2026-11-18 18:33:16.571841+00
144	120	Aspel SAE	aspel sae	https://saeportaldeclientes.aspel.com.mx/wp-content/uploads/2023/06/S023_Abrir_bases_de_datos_Aspel_SAE_80.pdf	9	2026-11-19 14:39:24.490893+00
146	121	Alegra	alegra	https://developer.alegra.com/reference/autenticaci%C3%B3n	9	2026-11-19 14:40:01.988999+00
147	122	Banco Central del Uruguay (BCU)	central del bcu	https://www.gub.uy/tramites/solicitud-informacion-contable-instituciones	11	2026-11-19 14:51:11.087168+00
148	123	Créditos Directos	creditos directos	https://prometeoapi.com/llms.txt	11	2026-11-19 14:51:25.990662+00
149	124	CobrosWAP	cobroswap	https://prometeoapi.com/llms.txt	11	2026-11-19 14:51:26.15273+00
159	125	Banco de la República Oriental del Uruguay (BROU)	de la republica oriental del brou	https://www.brou.com.uy/documents/20182/135410/formato-proveedores.pdf/1ee4968f-e7c1-4cdd-b31f-85d17b1b5d15	18	2026-11-19 19:25:05.196535+00
166	126	Provincia CF BAPRO	provincia cf bapro	https://www.brou.com.uy/documents/20182/135410/formato-proveedores.pdf/1ee4968f-e7c1-4cdd-b31f-85d17b1b5d15	18	2026-11-19 19:25:05.789922+00
172	127	Aspel	aspel	https://iconet.com.mx/descarga-gratis-todos-los-layouts-de-los-sistemas-aspel-ahora-mismo/	18	2026-11-19 19:25:44.55689+00
174	128	Aspel COI	aspel coi	https://iconet.com.mx/descarga-gratis-todos-los-layouts-de-los-sistemas-aspel-ahora-mismo/	18	2026-11-19 19:25:44.917298+00
175	129	Aspel NOI	aspel noi	https://iconet.com.mx/descarga-gratis-todos-los-layouts-de-los-sistemas-aspel-ahora-mismo/	18	2026-11-19 19:25:45.034869+00
176	130	Aspel BANCO	aspel banco	https://iconet.com.mx/descarga-gratis-todos-los-layouts-de-los-sistemas-aspel-ahora-mismo/	18	2026-11-19 19:25:45.163058+00
177	131	Aspel CAJA	aspel caja	https://iconet.com.mx/descarga-gratis-todos-los-layouts-de-los-sistemas-aspel-ahora-mismo/	18	2026-11-19 19:25:45.301332+00
178	132	Aspel PROD	aspel prod	https://iconet.com.mx/descarga-gratis-todos-los-layouts-de-los-sistemas-aspel-ahora-mismo/	18	2026-11-19 19:25:45.450479+00
179	133	Aspel FACTURE	aspel facture	https://iconet.com.mx/descarga-gratis-todos-los-layouts-de-los-sistemas-aspel-ahora-mismo/	18	2026-11-19 19:25:45.615419+00
180	134	Aspel ADM	aspel adm	https://iconet.com.mx/descarga-gratis-todos-los-layouts-de-los-sistemas-aspel-ahora-mismo/	18	2026-11-19 19:25:45.743299+00
181	135	Aspel SIIGO Nube	aspel siigo nube	https://iconet.com.mx/descarga-gratis-todos-los-layouts-de-los-sistemas-aspel-ahora-mismo/	18	2026-11-19 19:25:45.869386+00
182	136	Siigo Fiscal	siigo fiscal	https://iconet.com.mx/descarga-gratis-todos-los-layouts-de-los-sistemas-aspel-ahora-mismo/	18	2026-11-19 19:25:46.009031+00
183	137	BBVA México (Bancomer)	bbva bancomer	https://iconet.com.mx/descarga-gratis-todos-los-layouts-de-los-sistemas-aspel-ahora-mismo/	18	2026-11-19 19:25:46.165674+00
184	120	Aspel	aspel	\N	19	2026-11-19 19:46:07.270328+00
185	120	Aspel ADM	aspel adm	\N	19	2026-11-19 19:46:07.270328+00
186	120	Aspel BANCO	aspel banco	\N	19	2026-11-19 19:46:07.270328+00
187	120	Aspel CAJA	aspel caja	\N	19	2026-11-19 19:46:07.270328+00
188	120	Aspel COI	aspel coi	\N	19	2026-11-19 19:46:07.270328+00
189	120	Aspel FACTURE	aspel facture	\N	19	2026-11-19 19:46:07.270328+00
190	120	Aspel NOI	aspel noi	\N	19	2026-11-19 19:46:07.270328+00
191	120	Aspel PROD	aspel prod	\N	19	2026-11-19 19:46:07.270328+00
193	120	Aspel SIIGO Nube	aspel siigo nube	\N	19	2026-11-19 19:46:07.270328+00
195	18	BBVA México (Bancomer)	bbva bancomer	\N	19	2026-11-19 19:46:07.270328+00
197	102	Banco de la República Oriental del Uruguay (BROU)	de la republica oriental del brou	\N	19	2026-11-19 19:46:07.270328+00
198	125	Banco de la República Oriental del Uruguay	de la republica oriental del	https://www.bcu.gub.uy/Servicios-Financieros-SSF/Paginas/bancos_Instituciones_Lst.aspx	25	2026-11-20 17:52:23.107556+00
209	138	ABITAB	abitab	https://www.gub.uy/direccion-general-impositiva/guia-ingreso-facturacion-electronica	25	2026-11-20 17:52:31.879682+00
227	137	BBVA MEXICO	bbva	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	25	2026-11-20 17:53:18.449276+00
268	139	MERCADO PAGO W	mercado pago w	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	25	2026-11-20 17:53:19.042838+00
269	140	MEXPAGO	mexpago	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	25	2026-11-20 17:53:19.08715+00
270	141	NVIO	nvio	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	25	2026-11-20 17:53:19.130847+00
271	142	PEIBO	peibo	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	25	2026-11-20 17:53:19.17089+00
272	143	PPBALANCEMX	ppbalancemx	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	25	2026-11-20 17:53:19.216523+00
273	144	SPIN BY OXXO	spin by oxxo	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	25	2026-11-20 17:53:19.268946+00
274	145	STP	stp	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	25	2026-11-20 17:53:19.31704+00
275	146	ALTOR	altor	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	25	2026-11-20 17:53:19.364542+00
276	147	FINAMEX	finamex	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	25	2026-11-20 17:53:19.415764+00
277	148	GBM	gbm	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	25	2026-11-20 17:53:19.463418+00
278	149	KUSPIT	kuspit	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	25	2026-11-20 17:53:19.513076+00
279	150	MASARI	masari	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	25	2026-11-20 17:53:19.563+00
280	151	MONEXCB	monexcb	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	25	2026-11-20 17:53:19.611901+00
281	152	TRF	trf	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	25	2026-11-20 17:53:19.658801+00
282	153	VALMEX	valmex	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	25	2026-11-20 17:53:19.700288+00
283	154	VALUE	value	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	25	2026-11-20 17:53:19.748466+00
284	155	ASP INTEGRA OPC	asp integra opc	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	25	2026-11-20 17:53:19.8005+00
285	156	CREDICAPITAL	credicapital	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	25	2026-11-20 17:53:19.850256+00
286	157	CREDICLUB	crediclub	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	25	2026-11-20 17:53:19.900376+00
287	158	FINCOMUN	fincomun	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	25	2026-11-20 17:53:19.946699+00
288	159	FONDEADORA	fondeadora	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	25	2026-11-20 17:53:19.991934+00
289	160	KLAR	klar	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	25	2026-11-20 17:53:20.04181+00
290	161	LIBERTAD	libertad	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	25	2026-11-20 17:53:20.089546+00
291	162	UNAGRA	unagra	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	25	2026-11-20 17:53:20.138868+00
294	163	TESORED	tesored	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	25	2026-11-20 17:53:20.258578+00
295	164	TRANSFER DIRECT	transfer direct	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	25	2026-11-20 17:53:20.307186+00
296	165	CAJA POP MEXICA	caja pop mexica	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	25	2026-11-20 17:53:20.349782+00
297	166	CAJA TELEFONIST	caja telefonist	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	25	2026-11-20 17:53:20.392683+00
298	167	COOPDESARROLLO	coopdesarrollo	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	25	2026-11-20 17:53:20.435191+00
299	168	CRISTOBAL COLON	cristobal colon	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	25	2026-11-20 17:53:20.476994+00
300	169	TRANSFER	transfer	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	25	2026-11-20 17:53:20.518278+00
301	170	PROFUTURO	profuturo	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	25	2026-11-20 17:53:20.561297+00
302	171	FONDO (FIRA)	fondo fira	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	25	2026-11-20 17:53:20.605678+00
303	172	INDEVAL	indeval	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	25	2026-11-20 17:53:20.654214+00
327	173	INTERCAM	intercam	https://www.banxico.org.mx/sistemas-de-pago/codi-avances-banco-mexico.html	25	2026-11-20 17:53:37.335004+00
354	125	BROU - Banco de la República Oriental del Uruguay	brou banco de la republica oriental del	https://docs.dlocal.com/docs/uruguay-payouts-v3	25	2026-11-20 17:54:46.134986+00
355	125	BROU	brou	https://docs.dlocal.com/docs/uruguay-payouts-v3	25	2026-11-20 17:54:46.142415+00
359	71	MONEXCB	monexcb	\N	29	2026-11-20 18:37:24.312637+00
360	145	Sistema de Transferencias y Pagos STP, S.A. de C.V.	sistema de transferencias y pagos stp	\N	29	2026-11-20 18:37:24.312637+00
362	86	TRANSFER DIRECT	transfer direct	\N	29	2026-11-20 18:37:24.312637+00
364	72	TRF	trf	\N	29	2026-11-20 18:37:24.312637+00
\.


ALTER TABLE public.counterparty_aliases ENABLE TRIGGER ALL;

--
-- Data for Name: counterparty_merges; Type: TABLE DATA; Schema: public; Owner: -
--

ALTER TABLE public.counterparty_merges DISABLE TRIGGER ALL;

COPY public.counterparty_merges (id, merged_id, canonical_id, reason, run_id, valid_at) FROM stdin;
1	113	103	unificación por clave (UY, citibank)	7	2026-11-19 14:24:16.399455+00
2	127	120	unificación por clave (MX, aspel-siigo-nube)	19	2026-11-19 19:46:07.270328+00
3	134	120	unificación por clave (MX, aspel-siigo-nube)	19	2026-11-19 19:46:07.270328+00
4	130	120	unificación por clave (MX, aspel-siigo-nube)	19	2026-11-19 19:46:07.270328+00
5	131	120	unificación por clave (MX, aspel-siigo-nube)	19	2026-11-19 19:46:07.270328+00
6	128	120	unificación por clave (MX, aspel-siigo-nube)	19	2026-11-19 19:46:07.270328+00
7	133	120	unificación por clave (MX, aspel-siigo-nube)	19	2026-11-19 19:46:07.270328+00
8	129	120	unificación por clave (MX, aspel-siigo-nube)	19	2026-11-19 19:46:07.270328+00
9	132	120	unificación por clave (MX, aspel-siigo-nube)	19	2026-11-19 19:46:07.270328+00
10	135	120	unificación por clave (MX, aspel-siigo-nube)	19	2026-11-19 19:46:07.270328+00
11	137	18	unificación por clave (MX, bbva-bancomer)	19	2026-11-19 19:46:07.270328+00
12	125	102	unificación por clave (UY, de-la-republica-oriental-del-brou)	19	2026-11-19 19:46:07.270328+00
13	151	71	unificación por clave (MX, monex-casa-de-bolsa)	29	2026-11-20 18:37:24.312637+00
14	65	145	unificación por clave (MX, sistema-de-transferencias-y-pagos-stp)	29	2026-11-20 18:37:24.312637+00
15	164	86	unificación por clave (MX, transfer-directo)	29	2026-11-20 18:37:24.312637+00
16	152	72	unificación por clave (MX, trf-casa-de-bolsa)	29	2026-11-20 18:37:24.312637+00
\.


ALTER TABLE public.counterparty_merges ENABLE TRIGGER ALL;

--
-- Data for Name: counterparty_versions; Type: TABLE DATA; Schema: public; Owner: -
--

ALTER TABLE public.counterparty_versions DISABLE TRIGGER ALL;

COPY public.counterparty_versions (id, counterparty_id, run_id, name, subtype, tax_id, website, valid_at) FROM stdin;
1	1	1	ACTINVER	bank	\N	\N	2026-11-18 18:12:55.045506+00
2	2	1	AFIRME	bank	\N	\N	2026-11-18 18:12:55.128636+00
3	3	1	AZTECA	bank	\N	\N	2026-11-18 18:12:55.200685+00
4	4	1	BAJIO	bank	\N	\N	2026-11-18 18:12:55.268319+00
5	5	1	BANAMEX	bank	\N	\N	2026-11-18 18:12:55.347993+00
6	6	1	BANCO COVALTO	bank	\N	\N	2026-11-18 18:12:55.441112+00
7	7	1	BANCO S3	bank	\N	\N	2026-11-18 18:12:55.551306+00
8	8	1	BANCOPPEL	bank	\N	\N	2026-11-18 18:12:55.647765+00
9	9	1	BANCREA	bank	\N	\N	2026-11-18 18:12:55.736418+00
10	10	1	BANK OF AMERICA	bank	\N	\N	2026-11-18 18:12:55.836308+00
11	11	1	BANK OF CHINA	bank	\N	\N	2026-11-18 18:12:55.942581+00
12	12	1	BANKAOOL	bank	\N	\N	2026-11-18 18:12:56.085702+00
13	13	1	BANORTE	bank	\N	\N	2026-11-18 18:12:56.195647+00
14	14	1	BANREGIO	bank	\N	\N	2026-11-18 18:12:56.277804+00
15	15	1	BANSI	bank	\N	\N	2026-11-18 18:12:56.357163+00
16	16	1	BARCLAYS	bank	\N	\N	2026-11-18 18:12:56.444666+00
17	17	1	BBASE	bank	\N	\N	2026-11-18 18:12:56.545673+00
18	18	1	BBVA MEXICO	bank	\N	\N	2026-11-18 18:12:56.630786+00
19	19	1	BMONEX	bank	\N	\N	2026-11-18 18:12:56.726201+00
20	20	1	CITI MEXICO	bank	\N	\N	2026-11-18 18:12:56.811567+00
21	21	1	COMPARTAMOS	bank	\N	\N	2026-11-18 18:12:56.881583+00
22	22	1	CONSUBANCO	bank	\N	\N	2026-11-18 18:12:56.96012+00
23	23	1	DONDE	bank	\N	\N	2026-11-18 18:12:57.032164+00
24	24	1	HEY BANCO	bank	\N	\N	2026-11-18 18:12:57.108876+00
25	25	1	HSBC	bank	\N	\N	2026-11-18 18:12:57.176559+00
26	26	1	ICBC	bank	\N	\N	2026-11-18 18:12:57.250502+00
27	27	1	INBURSA	bank	\N	\N	2026-11-18 18:12:57.340806+00
28	28	1	INMOBILIARIO	bank	\N	\N	2026-11-18 18:12:57.428088+00
29	29	1	INTERCAM BANCO	bank	\N	\N	2026-11-18 18:12:57.539113+00
30	30	1	INVEX	bank	\N	\N	2026-11-18 18:12:57.617129+00
31	31	1	JP MORGAN	bank	\N	\N	2026-11-18 18:12:57.717611+00
32	32	1	KAPITAL	bank	\N	\N	2026-11-18 18:12:57.821114+00
33	33	1	MIFEL	bank	\N	\N	2026-11-18 18:12:57.915986+00
34	34	1	MIZUHO BANK	bank	\N	\N	2026-11-18 18:12:58.012459+00
35	35	1	MUFG	bank	\N	\N	2026-11-18 18:12:58.100487+00
36	36	1	MULTIVA BANCO	bank	\N	\N	2026-11-18 18:12:58.215838+00
37	37	1	NUBANK	bank	\N	\N	2026-11-18 18:12:58.30414+00
38	38	1	PAGATODO	bank	\N	\N	2026-11-18 18:12:58.397843+00
39	39	1	REVOLUT BANK	bank	\N	\N	2026-11-18 18:12:58.498362+00
40	40	1	SABADELL	bank	\N	\N	2026-11-18 18:12:58.58334+00
41	41	1	SANTANDER	bank	\N	\N	2026-11-18 18:12:58.974311+00
42	42	1	SCOTIABANK	bank	\N	\N	2026-11-18 18:12:59.162656+00
43	43	1	SHINHAN	bank	\N	\N	2026-11-18 18:12:59.866346+00
44	44	1	UALA	bank	\N	\N	2026-11-18 18:13:00.639998+00
45	45	1	VE POR MAS	bank	\N	\N	2026-11-18 18:13:00.75698+00
46	46	1	VOLKSWAGEN	bank	\N	\N	2026-11-18 18:13:00.817428+00
47	47	1	BABIEN	bank	\N	\N	2026-11-18 18:13:00.873033+00
48	48	1	BANCOMEXT	bank	\N	\N	2026-11-18 18:13:00.961242+00
49	49	1	BANJERCITO	bank	\N	\N	2026-11-18 18:13:01.013074+00
50	50	1	BANOBRAS	bank	\N	\N	2026-11-18 18:13:01.077421+00
51	51	1	HIPOTECARIA FED	bank	\N	\N	2026-11-18 18:13:01.127685+00
52	52	1	NAFIN	bank	\N	\N	2026-11-18 18:13:01.18147+00
53	53	1	ALBO	wallet	\N	\N	2026-11-18 18:13:01.237608+00
54	54	1	ARCUS FI	wallet	\N	\N	2026-11-18 18:13:01.313794+00
55	55	1	CASHI CUENTA	wallet	\N	\N	2026-11-18 18:13:01.439794+00
56	56	1	CLIP	wallet	\N	\N	2026-11-18 18:13:01.553079+00
57	57	1	CUENCA	wallet	\N	\N	2026-11-18 18:13:01.638073+00
58	58	1	DEP Y PAG DIG	wallet	\N	\N	2026-11-18 18:13:01.690102+00
59	59	1	MercadoLibre, S.A. de C.V.	wallet	\N	\N	2026-11-18 18:13:01.746549+00
60	60	1	MexPago Transacciones, S.A.P.I. de C.V.	wallet	\N	\N	2026-11-18 18:13:01.80059+00
61	61	1	NVIO Pagos México, S.A.P.I. de C.V.	wallet	\N	\N	2026-11-18 18:13:01.845962+00
62	62	1	Peibo Fintech, S.A.P.I. de C.V.	wallet	\N	\N	2026-11-18 18:13:01.890877+00
63	63	1	PayPal Payments México, S.A.P.I. de C.V.	wallet	\N	\N	2026-11-18 18:13:01.93956+00
64	64	1	Compropago, S.A. de C.V.	wallet	\N	\N	2026-11-18 18:13:01.986213+00
65	65	1	Sistema de Transferencias y Pagos STP, S.A. de C.V.	wallet	\N	\N	2026-11-18 18:13:02.042309+00
66	66	1	Altor Casa de Bolsa, S.A. de C.V.	other	\N	\N	2026-11-18 18:13:02.097265+00
67	67	1	Casa de Bolsa Finamex, S.A.B. de C.V.	other	\N	\N	2026-11-18 18:13:02.149815+00
68	68	1	Grupo Bursátil Mexicano, S.A. de C.V., Casa de Bolsa	other	\N	\N	2026-11-18 18:13:02.205285+00
69	69	1	Kuspit Casa de Bolsa, S.A. de C.V.	other	\N	\N	2026-11-18 18:13:02.252884+00
70	70	1	Masari Casa de Bolsa, S.A.	other	\N	\N	2026-11-18 18:13:02.298553+00
71	71	1	Monex Casa de Bolsa, S.A. de C.V.	other	\N	\N	2026-11-18 18:13:02.354115+00
72	72	1	TRF Casa de Bolsa, S.A. de C.V.	other	\N	\N	2026-11-18 18:13:02.422317+00
73	73	1	Valores Mexicanos Casa de Bolsa, S.A. de C.V.	other	\N	\N	2026-11-18 18:13:02.483184+00
74	74	1	Value, S.A. de C.V., Casa de Bolsa, Value Grupo Financiero	other	\N	\N	2026-11-18 18:13:02.539242+00
75	75	1	Opciones Empresariales del Noreste, S.A. de C.V., Sociedad Financiera Popular	fintech	\N	\N	2026-11-18 18:13:02.599626+00
76	76	1	Solución Asea, S.A. de C.V., Sociedad Financiera Popular	fintech	\N	\N	2026-11-18 18:13:02.654756+00
77	77	1	Crediclub, S.A. de C.V., Sociedad Financiera Popular	fintech	\N	\N	2026-11-18 18:13:02.756701+00
78	78	1	Fincomún Servicios Financieros, S.A. de C.V., Sociedad Financiera Popular	fintech	\N	\N	2026-11-18 18:13:02.824709+00
79	79	1	Fondea Technologies, S.A. de C.V., Sociedad Financiera Popular	fintech	\N	\N	2026-11-18 18:13:02.884815+00
80	80	1	KLAR TECHNOLOGIES, S.A. DE C.V., Sociedad Financiera Popular	fintech	\N	\N	2026-11-18 18:13:02.933763+00
81	81	1	Libertad Servicios Financieros, S.A. de C.V., Sociedad Financiera Popular	fintech	\N	\N	2026-11-18 18:13:02.991264+00
82	82	1	Unagra, S.A. de C.V., Sociedad Financiera Popular	fintech	\N	\N	2026-11-18 18:13:03.043171+00
83	83	1	FINCO PAY, S.A. de C.V.	fintech	\N	\N	2026-11-18 18:13:03.099646+00
84	84	1	FINTOC, S.A. de C.V.	fintech	\N	\N	2026-11-18 18:13:03.149497+00
85	85	1	Cobre Technology, S.A. de C.V.	fintech	\N	\N	2026-11-18 18:13:03.204344+00
86	86	1	Transfer Directo México, S.A. de C.V.	fintech	\N	\N	2026-11-18 18:13:03.253208+00
87	87	1	Caja Popular Mexicana, S.C. de A.P. de R.L. de C.V.	fintech	\N	\N	2026-11-18 18:13:03.354039+00
88	88	1	Caja de Ahorro de los Telefonistas, S.C. de A.P. de R.L. de C.V.	fintech	\N	\N	2026-11-18 18:13:03.412249+00
89	89	1	Coopdesarrollo, S.C. de A.P. de R.L. de C.V.	fintech	\N	\N	2026-11-18 18:13:03.479809+00
90	90	1	Caja Popular Cristóbal Colón, S.C. de R.L. de C.V.	fintech	\N	\N	2026-11-18 18:13:03.533261+00
92	92	1	Profuturo Afore, S.A. de C.V.	other	\N	\N	2026-11-18 18:13:03.636154+00
94	94	1	Indeval, S.A. de C.V. Institución para el Depósito de Valores	other	\N	\N	2026-11-18 18:13:03.755499+00
91	91	1	Operadora de Pagos Móviles México, S.A. de C.V.	other	\N	\N	2026-11-18 18:13:03.582351+00
93	93	1	Fondo de Garantía y Fomento para la Agricultura, Ganadería y Avicultura	other	\N	\N	2026-11-18 18:13:03.693123+00
95	95	2	Banco Bilbao Vizcaya Argentaria	bank	\N	\N	2026-11-18 18:13:21.603467+00
96	96	2	Banco de la Nación Argentina	bank	\N	\N	2026-11-18 18:13:21.710612+00
97	97	2	Banco Hipotecario del Uruguay	bank	\N	\N	2026-11-18 18:13:21.815504+00
98	98	2	Banco ITAU	bank	\N	\N	2026-11-18 18:13:21.912312+00
99	99	2	Banco Santander	bank	\N	\N	2026-11-18 18:13:22.008643+00
100	100	2	Banque Heritage	bank	\N	\N	2026-11-18 18:13:22.516745+00
101	101	2	Bapro	other	\N	\N	2026-11-18 18:13:22.73271+00
102	102	2	BROU - Banco de la República Oriental del Uruguay	bank	\N	\N	2026-11-18 18:13:22.95438+00
103	103	2	Citibank N.A. Sucursal	bank	\N	\N	2026-11-18 18:13:23.108424+00
104	104	2	HSBC Bank	bank	\N	\N	2026-11-18 18:13:23.226346+00
105	105	2	Mi Dinero	other	\N	\N	2026-11-18 18:13:23.348318+00
106	106	2	Oca Blue	other	\N	\N	2026-11-18 18:13:23.42725+00
107	107	2	Prex	other	\N	\N	2026-11-18 18:13:23.507459+00
108	108	2	Redpagos	other	\N	\N	2026-11-18 18:13:23.597491+00
109	109	2	Scotiabank	bank	\N	\N	2026-11-18 18:13:23.696291+00
110	102	2	BROU	bank	\N	\N	2026-11-18 18:13:23.771076+00
111	97	2	BHU	bank	\N	\N	2026-11-18 18:13:23.864947+00
112	98	2	Itau	bank	\N	\N	2026-11-18 18:13:23.943962+00
113	99	2	Santander	bank	\N	\N	2026-11-18 18:13:24.02195+00
114	100	2	Heritage	bank	\N	\N	2026-11-18 18:13:24.128915+00
115	103	2	Citibank	bank	\N	\N	2026-11-18 18:13:24.213288+00
116	110	2	HSBC	bank	\N	\N	2026-11-18 18:13:24.302223+00
117	96	2	Nacion	bank	\N	\N	2026-11-18 18:13:24.377555+00
118	95	2	BBVA	bank	\N	\N	2026-11-18 18:13:24.465615+00
119	102	3	Banco de la República Oriental del Uruguay	bank	\N	\N	2026-11-18 18:14:14.835983+00
120	97	3	Banco Hipotecario del Uruguay	bank	\N	\N	2026-11-18 18:14:14.890542+00
121	111	3	Banco BANDES Uruguay S.A.	bank	\N	\N	2026-11-18 18:14:14.961242+00
122	95	3	Banco Bilbao Vizcaya Argentaria Uruguay S.A.	bank	\N	\N	2026-11-18 18:14:15.009205+00
123	112	3	Banco BTG Pactual Uruguay S.A.	bank	\N	\N	2026-11-18 18:14:15.085277+00
124	96	3	Banco de la Nación Argentina (Sucursal Uruguay)	bank	\N	\N	2026-11-18 18:14:15.189512+00
125	98	3	Banco Itaú Uruguay S.A.	bank	\N	\N	2026-11-18 18:14:15.241099+00
126	99	3	Banco Santander S.A.	bank	\N	\N	2026-11-18 18:14:15.32122+00
127	100	3	Banque Heritage (Uruguay) S.A.	bank	\N	\N	2026-11-18 18:14:15.428301+00
128	103	3	Citibank N.A. (Sucursal Uruguay)	bank	\N	\N	2026-11-18 18:14:15.549033+00
129	109	3	Scotiabank Uruguay S.A.	bank	\N	\N	2026-11-18 18:14:15.601524+00
130	113	4	Citi	bank	\N	\N	2026-11-18 18:16:37.240975+00
131	114	4	SAP	erp	\N	\N	2026-11-18 18:16:37.406377+00
132	18	5	BBVA México	bank	\N	https://www.bbva.mx	2026-11-18 18:32:50.889553+00
133	103	5	Citi	bank	\N	\N	2026-11-18 18:33:00.020907+00
134	40	5	Banco Sabadell, S.A., Institución de Banca Múltiple	bank	\N	\N	2026-11-18 18:33:08.94334+00
135	115	5	CONTPAQi® Contabilidad	accounting	\N	\N	2026-11-18 18:33:10.293222+00
136	116	5	CONTPAQi® Bancos	accounting	\N	\N	2026-11-18 18:33:11.110844+00
137	117	5	CONTPAQi® Nóminas	other	\N	\N	2026-11-18 18:33:12.434412+00
138	118	5	CONTPAQi® Comercial Premium	erp	\N	\N	2026-11-18 18:33:14.334428+00
139	119	5	CONTPAQi® XML en línea	invoicing	\N	\N	2026-11-18 18:33:17.169616+00
140	120	9	Aspel SAE	erp	\N	\N	2026-11-19 14:39:25.147664+00
141	121	9	Alegra	invoicing	\N	https://app.alegra.com	2026-11-19 14:40:02.047655+00
142	122	11	Banco Central del Uruguay (BCU)	bank	\N	\N	2026-11-19 14:51:11.146966+00
143	123	11	Créditos Directos	other	\N	\N	2026-11-19 14:51:26.063274+00
144	124	11	CobrosWAP	other	\N	\N	2026-11-19 14:51:26.171997+00
145	98	18	Banco Itaú	bank	\N	\N	2026-11-19 19:24:52.144466+00
146	111	18	Banco Bandes Uruguay S.A.	bank	\N	\N	2026-11-19 19:24:52.398953+00
147	103	18	Citibank N.A. Sucursal Uruguay	bank	\N	\N	2026-11-19 19:24:52.490964+00
148	104	18	HSBC Bank (Uruguay) S.A.	bank	\N	\N	2026-11-19 19:24:52.606478+00
149	96	18	Banco de la Nación Argentina	bank	\N	\N	2026-11-19 19:24:52.686157+00
150	125	18	Banco de la República Oriental del Uruguay (BROU)	bank	\N	\N	2026-11-19 19:25:05.232099+00
151	95	18	BBVA	bank	\N	\N	2026-11-19 19:25:05.321299+00
152	109	18	Scotiabank	bank	\N	\N	2026-11-19 19:25:05.416797+00
153	100	18	Heritage	bank	\N	\N	2026-11-19 19:25:05.525372+00
154	99	18	Santander	bank	\N	\N	2026-11-19 19:25:05.601998+00
155	97	18	BHU	bank	\N	\N	2026-11-19 19:25:05.669339+00
156	126	18	Provincia CF BAPRO	bank	\N	\N	2026-11-19 19:25:05.809304+00
157	98	18	Itaú	bank	\N	\N	2026-11-19 19:25:05.887737+00
158	111	18	Banco Bandes Uruguay	bank	\N	\N	2026-11-19 19:25:05.966918+00
159	103	18	Citi	bank	\N	\N	2026-11-19 19:25:06.053526+00
160	116	18	CONTPAQi Bancos®	other	\N	\N	2026-11-19 19:25:20.260034+00
161	13	18	Banorte	bank	\N	\N	2026-11-19 19:25:20.358555+00
162	127	18	Aspel	other	\N	\N	2026-11-19 19:25:44.763119+00
163	128	18	Aspel COI	accounting	\N	\N	2026-11-19 19:25:44.937941+00
164	129	18	Aspel NOI	other	\N	\N	2026-11-19 19:25:45.064064+00
165	130	18	Aspel BANCO	other	\N	\N	2026-11-19 19:25:45.193474+00
166	131	18	Aspel CAJA	pos	\N	\N	2026-11-19 19:25:45.331408+00
167	132	18	Aspel PROD	other	\N	\N	2026-11-19 19:25:45.485592+00
168	133	18	Aspel FACTURE	invoicing	\N	\N	2026-11-19 19:25:45.645416+00
169	134	18	Aspel ADM	other	\N	\N	2026-11-19 19:25:45.770922+00
170	135	18	Aspel SIIGO Nube	accounting	\N	\N	2026-11-19 19:25:45.899358+00
171	136	18	Siigo Fiscal	other	\N	\N	2026-11-19 19:25:46.039859+00
172	137	18	BBVA México (Bancomer)	bank	\N	\N	2026-11-19 19:25:46.197546+00
173	105	20	Mi Dinero	card_processor	\N	\N	2026-11-19 20:12:20.600197+00
174	106	21	Oca Blue	card_processor	\N	\N	2026-11-19 20:12:21.90155+00
175	107	22	Prex	card_processor	\N	\N	2026-11-19 20:12:23.689349+00
176	135	23	Aspel SAE	accounting	\N	\N	2026-11-19 20:12:25.137765+00
177	135	24	Aspel SAE	erp	\N	\N	2026-11-19 20:30:11.225314+00
178	138	25	ABITAB	other	\N	\N	2026-11-20 17:52:31.895768+00
179	139	25	MERCADO PAGO W	wallet	\N	\N	2026-11-20 17:53:19.050982+00
180	140	25	MEXPAGO	wallet	\N	\N	2026-11-20 17:53:19.095456+00
181	141	25	NVIO	wallet	\N	\N	2026-11-20 17:53:19.138658+00
182	142	25	PEIBO	wallet	\N	\N	2026-11-20 17:53:19.179514+00
183	143	25	PPBALANCEMX	wallet	\N	\N	2026-11-20 17:53:19.225179+00
184	144	25	SPIN BY OXXO	wallet	\N	\N	2026-11-20 17:53:19.277938+00
185	145	25	STP	wallet	\N	\N	2026-11-20 17:53:19.326343+00
186	146	25	ALTOR	other	\N	\N	2026-11-20 17:53:19.37364+00
187	147	25	FINAMEX	other	\N	\N	2026-11-20 17:53:19.425574+00
188	148	25	GBM	other	\N	\N	2026-11-20 17:53:19.473208+00
189	149	25	KUSPIT	other	\N	\N	2026-11-20 17:53:19.522973+00
190	150	25	MASARI	other	\N	\N	2026-11-20 17:53:19.572422+00
191	151	25	MONEXCB	other	\N	\N	2026-11-20 17:53:19.620775+00
192	152	25	TRF	other	\N	\N	2026-11-20 17:53:19.666701+00
193	153	25	VALMEX	other	\N	\N	2026-11-20 17:53:19.709852+00
194	154	25	VALUE	other	\N	\N	2026-11-20 17:53:19.758381+00
195	155	25	ASP INTEGRA OPC	fintech	\N	\N	2026-11-20 17:53:19.809974+00
196	156	25	CREDICAPITAL	fintech	\N	\N	2026-11-20 17:53:19.85839+00
197	157	25	CREDICLUB	fintech	\N	\N	2026-11-20 17:53:19.909913+00
198	158	25	FINCOMUN	fintech	\N	\N	2026-11-20 17:53:19.954565+00
199	159	25	FONDEADORA	fintech	\N	\N	2026-11-20 17:53:20.00096+00
200	160	25	KLAR	fintech	\N	\N	2026-11-20 17:53:20.051043+00
201	161	25	LIBERTAD	fintech	\N	\N	2026-11-20 17:53:20.098429+00
202	162	25	UNAGRA	fintech	\N	\N	2026-11-20 17:53:20.148811+00
203	83	25	FINCO PAY	fintech	\N	\N	2026-11-20 17:53:20.180385+00
204	84	25	FINTOC	fintech	\N	\N	2026-11-20 17:53:20.215391+00
205	163	25	TESORED	fintech	\N	\N	2026-11-20 17:53:20.26829+00
206	164	25	TRANSFER DIRECT	fintech	\N	\N	2026-11-20 17:53:20.315982+00
207	165	25	CAJA POP MEXICA	fintech	\N	\N	2026-11-20 17:53:20.358624+00
208	166	25	CAJA TELEFONIST	fintech	\N	\N	2026-11-20 17:53:20.401002+00
209	167	25	COOPDESARROLLO	fintech	\N	\N	2026-11-20 17:53:20.444007+00
210	168	25	CRISTOBAL COLON	fintech	\N	\N	2026-11-20 17:53:20.485473+00
211	169	25	TRANSFER	other	\N	\N	2026-11-20 17:53:20.526508+00
212	170	25	PROFUTURO	other	\N	\N	2026-11-20 17:53:20.569197+00
213	171	25	FONDO (FIRA)	other	\N	\N	2026-11-20 17:53:20.61502+00
214	172	25	INDEVAL	other	\N	\N	2026-11-20 17:53:20.663969+00
215	44	25	UALÁ	fintech	\N	\N	2026-11-20 17:53:36.526329+00
216	53	25	ALBO	other	\N	\N	2026-11-20 17:53:36.649772+00
217	47	25	BABIEN	other	\N	\N	2026-11-20 17:53:36.7864+00
218	137	25	BBVA MÉXICO	bank	\N	\N	2026-11-20 17:53:37.07569+00
219	173	25	INTERCAM	bank	\N	\N	2026-11-20 17:53:37.368522+00
220	45	25	VE POR MÁS	bank	\N	\N	2026-11-20 17:53:37.62503+00
221	145	25	STP	other	\N	\N	2026-11-20 17:53:37.737448+00
222	95	25	Banco Bilbao Vizcaya Argentaria	bank	\N	\N	2026-11-20 17:54:44.632785+00
223	96	25	Banco de la Nación Argentina	bank	\N	\N	2026-11-20 17:54:44.715688+00
224	98	25	Itaú	bank	\N	\N	2026-11-20 17:54:44.846205+00
225	99	25	Banco Santander	bank	\N	\N	2026-11-20 17:54:44.94016+00
226	100	25	Banque Heritage	bank	\N	\N	2026-11-20 17:54:45.020279+00
227	101	25	Bapro	bank	\N	\N	2026-11-20 17:54:45.115154+00
228	125	25	Banco de la República Oriental del Uruguay (BROU)	bank	\N	\N	2026-11-20 17:54:45.201186+00
229	103	25	Citibank N.A. Sucursal	bank	\N	\N	2026-11-20 17:54:45.528846+00
230	105	25	Mi Dinero	wallet	\N	\N	2026-11-20 17:54:45.731464+00
231	106	25	OCA Blue	other	\N	\N	2026-11-20 17:54:45.805232+00
232	107	25	Prex	wallet	\N	\N	2026-11-20 17:54:45.876248+00
233	109	25	Scotiabank	bank	\N	\N	2026-11-20 17:54:45.997503+00
234	98	25	Banco ITAU	bank	\N	\N	2026-11-20 17:54:46.07315+00
235	125	25	BROU - Banco de la República Oriental del Uruguay	bank	\N	\N	2026-11-20 17:54:46.161291+00
236	104	25	HSBC Bank	bank	\N	\N	2026-11-20 17:54:46.263993+00
237	105	26	Mi Dinero	card_processor	\N	\N	2026-11-20 18:24:57.726251+00
238	106	27	OCA Blue	card_processor	\N	\N	2026-11-20 18:25:06.731281+00
239	107	28	Prex	card_processor	\N	\N	2026-11-20 18:25:17.127568+00
240	71	30	Monex Casa de Bolsa, S.A. de C.V.	other	\N	\N	2026-11-20 18:42:00.435309+00
241	72	31	TRF Casa de Bolsa, S.A. de C.V.	other	\N	\N	2026-11-20 18:42:11.270297+00
242	86	32	Transfer Directo México, S.A. de C.V.	fintech	\N	\N	2026-11-20 18:42:29.688436+00
243	145	33	Sistema de Transferencias y Pagos STP, S.A. de C.V.	wallet	\N	\N	2026-11-20 18:42:40.240593+00
244	84	34	FINTOC, S.A. de C.V.	fintech	\N	\N	2026-11-20 19:35:37.351415+00
\.


ALTER TABLE public.counterparty_versions ENABLE TRIGGER ALL;

--
-- Data for Name: evidence; Type: TABLE DATA; Schema: public; Owner: -
--

ALTER TABLE public.evidence DISABLE TRIGGER ALL;

COPY public.evidence (id, subject_type, subject_version_id, claim, source_url, fetched_at, quote, content_hash, quote_verified) FROM stdin;
1	counterparty_version	1	Contraparte ACTINVER	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	2026-11-18 18:12:55.057997+00	ACTINVER Banco Actinver, S.A., Institución de Banca Múltiple, Grupo Financiero Actinver	8107c2178371a75ce4fb8e2a5c3d2e70e319a043f81fbe444e4c215e43b30e83	t
2	counterparty_version	2	Contraparte AFIRME	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	2026-11-18 18:12:55.138351+00	AFIRME Banca Afirme, S.A., Institución de Banca Múltiple, Afirme Grupo Financiero	8107c2178371a75ce4fb8e2a5c3d2e70e319a043f81fbe444e4c215e43b30e83	t
3	counterparty_version	3	Contraparte AZTECA	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	2026-11-18 18:12:55.207959+00	AZTECA Banco Azteca, S.A., Institución de Banca Múltiple	8107c2178371a75ce4fb8e2a5c3d2e70e319a043f81fbe444e4c215e43b30e83	t
4	counterparty_version	4	Contraparte BAJIO	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	2026-11-18 18:12:55.280147+00	BAJIO Banco del Bajío, S.A., Institución de Banca Múltiple	8107c2178371a75ce4fb8e2a5c3d2e70e319a043f81fbe444e4c215e43b30e83	t
5	counterparty_version	5	Contraparte BANAMEX	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	2026-11-18 18:12:55.358321+00	BANAMEX Banco Nacional de México, S.A., Integrante del Grupo Financiero Banamex	8107c2178371a75ce4fb8e2a5c3d2e70e319a043f81fbe444e4c215e43b30e83	t
6	counterparty_version	6	Contraparte BANCO COVALTO	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	2026-11-18 18:12:55.450517+00	BANCO COVALTO Banco Covalto, S.A., Institución de Banca Múltiple	8107c2178371a75ce4fb8e2a5c3d2e70e319a043f81fbe444e4c215e43b30e83	t
7	counterparty_version	7	Contraparte BANCO S3	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	2026-11-18 18:12:55.567055+00	BANCO S3 Banco S3 Caceis México, S.A., Institución de Banca Múltiple	8107c2178371a75ce4fb8e2a5c3d2e70e319a043f81fbe444e4c215e43b30e83	t
8	counterparty_version	8	Contraparte BANCOPPEL	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	2026-11-18 18:12:55.658923+00	BANCOPPEL BanCoppel, S.A., Institución de Banca Múltiple	8107c2178371a75ce4fb8e2a5c3d2e70e319a043f81fbe444e4c215e43b30e83	t
9	counterparty_version	9	Contraparte BANCREA	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	2026-11-18 18:12:55.749228+00	BANCREA Banco Bancrea, S.A., Institución de Banca Múltiple	8107c2178371a75ce4fb8e2a5c3d2e70e319a043f81fbe444e4c215e43b30e83	t
10	counterparty_version	10	Contraparte BANK OF AMERICA	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	2026-11-18 18:12:55.848345+00	BANK OF AMERICA Bank of America México, S.A., Institución de Banca Múltiple	8107c2178371a75ce4fb8e2a5c3d2e70e319a043f81fbe444e4c215e43b30e83	t
11	counterparty_version	11	Contraparte BANK OF CHINA	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	2026-11-18 18:12:55.953855+00	BANK OF CHINA Bank of China México, S.A., Institución de Banca Múltiple	8107c2178371a75ce4fb8e2a5c3d2e70e319a043f81fbe444e4c215e43b30e83	t
12	counterparty_version	12	Contraparte BANKAOOL	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	2026-11-18 18:12:56.099392+00	BANKAOOL Bankaool, S.A., Institución de Banca Múltiple	8107c2178371a75ce4fb8e2a5c3d2e70e319a043f81fbe444e4c215e43b30e83	t
13	counterparty_version	13	Contraparte BANORTE	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	2026-11-18 18:12:56.203205+00	BANORTE Banco Mercantil del Norte, S.A., Institución de Banca Múltiple, Grupo Financiero Banorte	8107c2178371a75ce4fb8e2a5c3d2e70e319a043f81fbe444e4c215e43b30e83	t
14	counterparty_version	14	Contraparte BANREGIO	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	2026-11-18 18:12:56.287546+00	BANREGIO Banco Regional, S.A., Institución de Banca Múltiple, Banregio Grupo Financiero	8107c2178371a75ce4fb8e2a5c3d2e70e319a043f81fbe444e4c215e43b30e83	t
15	counterparty_version	15	Contraparte BANSI	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	2026-11-18 18:12:56.370013+00	BANSI Bansi, S.A., Institución de Banca Múltiple	8107c2178371a75ce4fb8e2a5c3d2e70e319a043f81fbe444e4c215e43b30e83	t
16	counterparty_version	16	Contraparte BARCLAYS	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	2026-11-18 18:12:56.456016+00	BARCLAYS Barclays Bank México, S.A., Institución de Banca Multiple, Grupo Financiero Barclays México	8107c2178371a75ce4fb8e2a5c3d2e70e319a043f81fbe444e4c215e43b30e83	t
17	counterparty_version	17	Contraparte BBASE	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	2026-11-18 18:12:56.554706+00	BBASE Banco Base, S.A., Institución de Banca Múltiple, Grupo Financiero Base	8107c2178371a75ce4fb8e2a5c3d2e70e319a043f81fbe444e4c215e43b30e83	t
18	counterparty_version	18	Contraparte BBVA MEXICO	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	2026-11-18 18:12:56.640326+00	BBVA MEXICO BBVA México, S.A., Institución de Banca Múltiple, Grupo Financiero BBVA México	8107c2178371a75ce4fb8e2a5c3d2e70e319a043f81fbe444e4c215e43b30e83	t
19	counterparty_version	19	Contraparte BMONEX	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	2026-11-18 18:12:56.73711+00	BMONEX Banco Monex, S.A., Institución de Banca Múltiple, Monex Grupo Financiero	8107c2178371a75ce4fb8e2a5c3d2e70e319a043f81fbe444e4c215e43b30e83	t
20	counterparty_version	20	Contraparte CITI MEXICO	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	2026-11-18 18:12:56.817951+00	CITI MEXICO Banco Citi México, S.A., Institución de Banca Múltiple, Grupo Financiero Citi México	8107c2178371a75ce4fb8e2a5c3d2e70e319a043f81fbe444e4c215e43b30e83	t
21	counterparty_version	21	Contraparte COMPARTAMOS	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	2026-11-18 18:12:56.889783+00	COMPARTAMOS Banco Compartamos, S.A., Institución de Banca Múltiple	8107c2178371a75ce4fb8e2a5c3d2e70e319a043f81fbe444e4c215e43b30e83	t
22	counterparty_version	22	Contraparte CONSUBANCO	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	2026-11-18 18:12:56.967276+00	CONSUBANCO Consubanco, S.A., Institución de Banca Múltiple	8107c2178371a75ce4fb8e2a5c3d2e70e319a043f81fbe444e4c215e43b30e83	t
23	counterparty_version	23	Contraparte DONDE	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	2026-11-18 18:12:57.04485+00	DONDE Fundación Dondé Banco, S.A., Institución de Banca Múltiple	8107c2178371a75ce4fb8e2a5c3d2e70e319a043f81fbe444e4c215e43b30e83	t
24	counterparty_version	24	Contraparte HEY BANCO	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	2026-11-18 18:12:57.120614+00	HEY BANCO Hey Banco, S.A. Institución de Banca Múltiple, Banregio Grupo Financiero	8107c2178371a75ce4fb8e2a5c3d2e70e319a043f81fbe444e4c215e43b30e83	t
25	counterparty_version	25	Contraparte HSBC	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	2026-11-18 18:12:57.182565+00	HSBC HSBC México, S.A., Institución de Banca Múltiple, Grupo Financiero HSBC	8107c2178371a75ce4fb8e2a5c3d2e70e319a043f81fbe444e4c215e43b30e83	t
27	counterparty_version	27	Contraparte INBURSA	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	2026-11-18 18:12:57.349418+00	INBURSA Banco Inbursa, S.A., Institución de Banca Múltiple, Grupo Financiero Inbursa	8107c2178371a75ce4fb8e2a5c3d2e70e319a043f81fbe444e4c215e43b30e83	t
29	counterparty_version	29	Contraparte INTERCAM BANCO	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	2026-11-18 18:12:57.549383+00	INTERCAM BANCO Intercam Banco, S.A., Institución de Banca Múltiple	8107c2178371a75ce4fb8e2a5c3d2e70e319a043f81fbe444e4c215e43b30e83	t
31	counterparty_version	31	Contraparte JP MORGAN	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	2026-11-18 18:12:57.739036+00	JP MORGAN Banco J.P. Morgan, S.A., Institución de Banca Múltiple, J.P. Morgan Grupo Financiero	8107c2178371a75ce4fb8e2a5c3d2e70e319a043f81fbe444e4c215e43b30e83	t
33	counterparty_version	33	Contraparte MIFEL	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	2026-11-18 18:12:57.928861+00	MIFEL Banca Mifel, S.A., Institución de Banca Múltiple, Grupo Financiero Mifel	8107c2178371a75ce4fb8e2a5c3d2e70e319a043f81fbe444e4c215e43b30e83	t
35	counterparty_version	35	Contraparte MUFG	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	2026-11-18 18:12:58.116548+00	MUFG MUFG Bank México, S.A., Institución de Banca Múltiple Filial	8107c2178371a75ce4fb8e2a5c3d2e70e319a043f81fbe444e4c215e43b30e83	t
37	counterparty_version	37	Contraparte NUBANK	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	2026-11-18 18:12:58.313885+00	NUBANK Nubank, S.A., Institución de Banca Múltiple	8107c2178371a75ce4fb8e2a5c3d2e70e319a043f81fbe444e4c215e43b30e83	t
39	counterparty_version	39	Contraparte REVOLUT BANK	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	2026-11-18 18:12:58.509113+00	REVOLUT BANK Revolut Bank, S.A., Institución de Banca Múltiple	8107c2178371a75ce4fb8e2a5c3d2e70e319a043f81fbe444e4c215e43b30e83	t
41	counterparty_version	41	Contraparte SANTANDER	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	2026-11-18 18:12:58.989742+00	SANTANDER Banco Santander (México), S.A., Institución de Banca Múltiple, Grupo Financiero Santander México	8107c2178371a75ce4fb8e2a5c3d2e70e319a043f81fbe444e4c215e43b30e83	t
43	counterparty_version	43	Contraparte SHINHAN	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	2026-11-18 18:12:59.966298+00	SHINHAN Banco Shinhan de México, S.A., Institución de Banca Múltiple	8107c2178371a75ce4fb8e2a5c3d2e70e319a043f81fbe444e4c215e43b30e83	t
45	counterparty_version	45	Contraparte VE POR MAS	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	2026-11-18 18:13:00.764637+00	VE POR MAS Banco Ve por Más, S.A., Institución de Banca Múltiple, Grupo Financiero Ve por Más	8107c2178371a75ce4fb8e2a5c3d2e70e319a043f81fbe444e4c215e43b30e83	t
47	counterparty_version	47	Contraparte BABIEN	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	2026-11-18 18:13:00.87936+00	BABIEN Banco del Bienestar, Sociedad Nacional de Crédito, Institución de Banca de Desarrollo	8107c2178371a75ce4fb8e2a5c3d2e70e319a043f81fbe444e4c215e43b30e83	t
49	counterparty_version	49	Contraparte BANJERCITO	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	2026-11-18 18:13:01.018207+00	BANJERCITO Banco Nacional del Ejército, Fuerza Aérea y la Armada, S.N.C.	8107c2178371a75ce4fb8e2a5c3d2e70e319a043f81fbe444e4c215e43b30e83	t
51	counterparty_version	51	Contraparte HIPOTECARIA FED	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	2026-11-18 18:13:01.133649+00	HIPOTECARIA FED Sociedad Hipotecaria Federal, Sociedad Nacional de Crédito, Institución de Banca de Desarrollo	8107c2178371a75ce4fb8e2a5c3d2e70e319a043f81fbe444e4c215e43b30e83	t
53	counterparty_version	53	Contraparte ALBO	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	2026-11-18 18:13:01.244194+00	ALBO Inteligencia en Finanzas, S.A.P.I. de C.V., Institución de Fondos de Pago Electrónico	8107c2178371a75ce4fb8e2a5c3d2e70e319a043f81fbe444e4c215e43b30e83	t
55	counterparty_version	55	Contraparte CASHI CUENTA	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	2026-11-18 18:13:01.451568+00	CASHI CUENTA Cartera Digital Wal-Mart, S.A. de C.V., Institución de Fondos de Pago Electrónico	8107c2178371a75ce4fb8e2a5c3d2e70e319a043f81fbe444e4c215e43b30e83	t
57	counterparty_version	57	Contraparte CUENCA	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	2026-11-18 18:13:01.64426+00	CUENCA Cuenca Tecnología Financiera, S.A. de C.V., Institución de Fondos de Pago Electrónico	8107c2178371a75ce4fb8e2a5c3d2e70e319a043f81fbe444e4c215e43b30e83	t
59	counterparty_version	59	Contraparte MercadoLibre, S.A. de C.V.	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	2026-11-18 18:13:01.752471+00	MERCADO PAGO W MercadoLibre, S.A. de C.V., Institución de Fondos de Pago Electrónico	8107c2178371a75ce4fb8e2a5c3d2e70e319a043f81fbe444e4c215e43b30e83	t
61	counterparty_version	61	Contraparte NVIO Pagos México, S.A.P.I. de C.V.	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	2026-11-18 18:13:01.851463+00	NVIO NVIO Pagos México, S.A.P.I. de C.V., Institución de Fondos de Pago Electrónico	8107c2178371a75ce4fb8e2a5c3d2e70e319a043f81fbe444e4c215e43b30e83	t
63	counterparty_version	63	Contraparte PayPal Payments México, S.A.P.I. de C.V.	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	2026-11-18 18:13:01.945359+00	PPBALANCEMX PayPal Payments México, S.A.P.I. de C.V., Institución de Fondos de Pago Electrónico	8107c2178371a75ce4fb8e2a5c3d2e70e319a043f81fbe444e4c215e43b30e83	t
65	counterparty_version	65	Contraparte Sistema de Transferencias y Pagos STP, S.A. de C.V.	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	2026-11-18 18:13:02.048729+00	STP Sistema de Transferencias y Pagos STP, S.A. de C.V., Institución de Fondos de Pago Electrónico	8107c2178371a75ce4fb8e2a5c3d2e70e319a043f81fbe444e4c215e43b30e83	t
67	counterparty_version	67	Contraparte Casa de Bolsa Finamex, S.A.B. de C.V.	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	2026-11-18 18:13:02.155155+00	FINAMEX Casa de Bolsa Finamex, S.A.B. de C.V.	8107c2178371a75ce4fb8e2a5c3d2e70e319a043f81fbe444e4c215e43b30e83	t
69	counterparty_version	69	Contraparte Kuspit Casa de Bolsa, S.A. de C.V.	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	2026-11-18 18:13:02.258788+00	KUSPIT Kuspit Casa de Bolsa, S.A. de C.V.	8107c2178371a75ce4fb8e2a5c3d2e70e319a043f81fbe444e4c215e43b30e83	t
26	counterparty_version	26	Contraparte ICBC	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	2026-11-18 18:12:57.260676+00	ICBC Industrial and Commercial Bank of China México, S.A., Institución de Banca Múltiple	8107c2178371a75ce4fb8e2a5c3d2e70e319a043f81fbe444e4c215e43b30e83	t
28	counterparty_version	28	Contraparte INMOBILIARIO	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	2026-11-18 18:12:57.439905+00	INMOBILIARIO Banco Inmobiliario Mexicano, S.A., Institución de Banca Múltiple	8107c2178371a75ce4fb8e2a5c3d2e70e319a043f81fbe444e4c215e43b30e83	t
30	counterparty_version	30	Contraparte INVEX	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	2026-11-18 18:12:57.628483+00	INVEX Banco Invex, S.A., Institución de Banca Múltiple, Invex Grupo Financiero	8107c2178371a75ce4fb8e2a5c3d2e70e319a043f81fbe444e4c215e43b30e83	t
32	counterparty_version	32	Contraparte KAPITAL	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	2026-11-18 18:12:57.843248+00	KAPITAL KPTL México Bank, S.A., Institución de Banca Múltiple, Kapital México Grupo Financiero	8107c2178371a75ce4fb8e2a5c3d2e70e319a043f81fbe444e4c215e43b30e83	t
34	counterparty_version	34	Contraparte MIZUHO BANK	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	2026-11-18 18:12:58.024645+00	MIZUHO BANK Mizuho Bank México, S.A., Institución de Banca Múltiple	8107c2178371a75ce4fb8e2a5c3d2e70e319a043f81fbe444e4c215e43b30e83	t
36	counterparty_version	36	Contraparte MULTIVA BANCO	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	2026-11-18 18:12:58.230778+00	MULTIVA BANCO Banco Multiva, S.A., Institución de Banca Múltiple, Grupo Financiero Multiva	8107c2178371a75ce4fb8e2a5c3d2e70e319a043f81fbe444e4c215e43b30e83	t
38	counterparty_version	38	Contraparte PAGATODO	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	2026-11-18 18:12:58.408969+00	PAGATODO Banco PagaTodo, S.A., Institución de Banca Múltiple	8107c2178371a75ce4fb8e2a5c3d2e70e319a043f81fbe444e4c215e43b30e83	t
40	counterparty_version	40	Contraparte SABADELL	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	2026-11-18 18:12:58.593875+00	SABADELL Banco Sabadell, S.A., Institución de Banca Múltiple	8107c2178371a75ce4fb8e2a5c3d2e70e319a043f81fbe444e4c215e43b30e83	t
42	counterparty_version	42	Contraparte SCOTIABANK	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	2026-11-18 18:12:59.182127+00	SCOTIABANK Scotiabank Inverlat, S.A., Institución de Banca Múltiple, Grupo Financiero Scotiabank Inverlat	8107c2178371a75ce4fb8e2a5c3d2e70e319a043f81fbe444e4c215e43b30e83	t
44	counterparty_version	44	Contraparte UALA	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	2026-11-18 18:13:00.657975+00	UALA Ualá, S.A. Institución de Banca Múltiple	8107c2178371a75ce4fb8e2a5c3d2e70e319a043f81fbe444e4c215e43b30e83	t
46	counterparty_version	46	Contraparte VOLKSWAGEN	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	2026-11-18 18:13:00.825184+00	VOLKSWAGEN Volkswagen Bank, S.A., Institución de Banca Múltiple	8107c2178371a75ce4fb8e2a5c3d2e70e319a043f81fbe444e4c215e43b30e83	t
48	counterparty_version	48	Contraparte BANCOMEXT	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	2026-11-18 18:13:00.96892+00	BANCOMEXT Banco Nacional de Comercio Exterior, S.N.C.	8107c2178371a75ce4fb8e2a5c3d2e70e319a043f81fbe444e4c215e43b30e83	t
50	counterparty_version	50	Contraparte BANOBRAS	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	2026-11-18 18:13:01.083545+00	BANOBRAS Banco Nacional de Obras y Servicios Públicos, S.N.C.	8107c2178371a75ce4fb8e2a5c3d2e70e319a043f81fbe444e4c215e43b30e83	t
52	counterparty_version	52	Contraparte NAFIN	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	2026-11-18 18:13:01.187288+00	NAFIN Nacional Financiera, S.N.C.	8107c2178371a75ce4fb8e2a5c3d2e70e319a043f81fbe444e4c215e43b30e83	t
54	counterparty_version	54	Contraparte ARCUS FI	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	2026-11-18 18:13:01.324403+00	ARCUS FI ARCUS F.I., S.A. de C.V., Institución de Fondos de Pago Electrónico	8107c2178371a75ce4fb8e2a5c3d2e70e319a043f81fbe444e4c215e43b30e83	t
56	counterparty_version	56	Contraparte CLIP	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	2026-11-18 18:13:01.564634+00	CLIP Clip AI, S.A. de C.V., Institución de Fondos de Pago Electrónico	8107c2178371a75ce4fb8e2a5c3d2e70e319a043f81fbe444e4c215e43b30e83	t
58	counterparty_version	58	Contraparte DEP Y PAG DIG	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	2026-11-18 18:13:01.696966+00	DEP Y PAG DIG Depósitos y Pagos Digitales S.A.P.I. de C.V., Institución de Fondos de Pago Electrónico	8107c2178371a75ce4fb8e2a5c3d2e70e319a043f81fbe444e4c215e43b30e83	t
60	counterparty_version	60	Contraparte MexPago Transacciones, S.A.P.I. de C.V.	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	2026-11-18 18:13:01.806073+00	MEXPAGO MexPago Transacciones, S.A.P.I. de C.V., Institución de Fondos de Pago Electrónico	8107c2178371a75ce4fb8e2a5c3d2e70e319a043f81fbe444e4c215e43b30e83	t
62	counterparty_version	62	Contraparte Peibo Fintech, S.A.P.I. de C.V.	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	2026-11-18 18:13:01.896145+00	PEIBO Peibo Fintech, S.A.P.I. de C.V., Institución de Fondos de Pago Electrónico	8107c2178371a75ce4fb8e2a5c3d2e70e319a043f81fbe444e4c215e43b30e83	t
64	counterparty_version	64	Contraparte Compropago, S.A. de C.V.	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	2026-11-18 18:13:01.991691+00	SPIN BY OXXO Compropago, S.A. de C.V., Institución de Fondos de Pago Electrónico	8107c2178371a75ce4fb8e2a5c3d2e70e319a043f81fbe444e4c215e43b30e83	t
66	counterparty_version	66	Contraparte Altor Casa de Bolsa, S.A. de C.V.	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	2026-11-18 18:13:02.10294+00	ALTOR Altor Casa de Bolsa, S.A. de C.V.	8107c2178371a75ce4fb8e2a5c3d2e70e319a043f81fbe444e4c215e43b30e83	t
68	counterparty_version	68	Contraparte Grupo Bursátil Mexicano, S.A. de C.V., Casa de Bolsa	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	2026-11-18 18:13:02.211315+00	GBM Grupo Bursátil Mexicano, S.A. de C.V., Casa de Bolsa	8107c2178371a75ce4fb8e2a5c3d2e70e319a043f81fbe444e4c215e43b30e83	t
70	counterparty_version	70	Contraparte Masari Casa de Bolsa, S.A.	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	2026-11-18 18:13:02.304981+00	MASARI Masari Casa de Bolsa, S.A.	8107c2178371a75ce4fb8e2a5c3d2e70e319a043f81fbe444e4c215e43b30e83	t
72	counterparty_version	72	Contraparte TRF Casa de Bolsa, S.A. de C.V.	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	2026-11-18 18:13:02.433422+00	TRF TRF Casa de Bolsa, S.A. de C.V.	8107c2178371a75ce4fb8e2a5c3d2e70e319a043f81fbe444e4c215e43b30e83	t
71	counterparty_version	71	Contraparte Monex Casa de Bolsa, S.A. de C.V.	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	2026-11-18 18:13:02.360682+00	MONEXCB Monex Casa de Bolsa, S.A. de C.V.	8107c2178371a75ce4fb8e2a5c3d2e70e319a043f81fbe444e4c215e43b30e83	t
73	counterparty_version	73	Contraparte Valores Mexicanos Casa de Bolsa, S.A. de C.V.	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	2026-11-18 18:13:02.488335+00	VALMEX Valores Mexicanos Casa de Bolsa, S.A. de C.V.	8107c2178371a75ce4fb8e2a5c3d2e70e319a043f81fbe444e4c215e43b30e83	t
75	counterparty_version	75	Contraparte Opciones Empresariales del Noreste, S.A. de C.V., Sociedad Financiera Popular	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	2026-11-18 18:13:02.605046+00	ASP INTEGRA OPC Opciones Empresariales del Noreste, S.A. de C.V., Sociedad Financiera Popular	8107c2178371a75ce4fb8e2a5c3d2e70e319a043f81fbe444e4c215e43b30e83	t
77	counterparty_version	77	Contraparte Crediclub, S.A. de C.V., Sociedad Financiera Popular	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	2026-11-18 18:13:02.772336+00	CREDICLUB Crediclub, S.A. de C.V., Sociedad Financiera Popular	8107c2178371a75ce4fb8e2a5c3d2e70e319a043f81fbe444e4c215e43b30e83	t
79	counterparty_version	79	Contraparte Fondea Technologies, S.A. de C.V., Sociedad Financiera Popular	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	2026-11-18 18:13:02.890615+00	FONDEADORA Fondea Technologies, S.A. de C.V., Sociedad Financiera Popular	8107c2178371a75ce4fb8e2a5c3d2e70e319a043f81fbe444e4c215e43b30e83	t
81	counterparty_version	81	Contraparte Libertad Servicios Financieros, S.A. de C.V., Sociedad Financiera Popular	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	2026-11-18 18:13:02.997053+00	LIBERTAD Libertad Servicios Financieros, S.A. de C.V., Sociedad Financiera Popular	8107c2178371a75ce4fb8e2a5c3d2e70e319a043f81fbe444e4c215e43b30e83	t
83	counterparty_version	83	Contraparte FINCO PAY, S.A. de C.V.	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	2026-11-18 18:13:03.104964+00	FINCO PAY FINCO PAY, S.A. de C.V.	8107c2178371a75ce4fb8e2a5c3d2e70e319a043f81fbe444e4c215e43b30e83	t
85	counterparty_version	85	Contraparte Cobre Technology, S.A. de C.V.	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	2026-11-18 18:13:03.210657+00	TESORED Cobre Technology, S.A. de C.V.	8107c2178371a75ce4fb8e2a5c3d2e70e319a043f81fbe444e4c215e43b30e83	t
87	counterparty_version	87	Contraparte Caja Popular Mexicana, S.C. de A.P. de R.L. de C.V.	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	2026-11-18 18:13:03.364927+00	CAJA POP MEXICA Caja Popular Mexicana, S.C. de A.P. de R.L. de C.V.	8107c2178371a75ce4fb8e2a5c3d2e70e319a043f81fbe444e4c215e43b30e83	t
89	counterparty_version	89	Contraparte Coopdesarrollo, S.C. de A.P. de R.L. de C.V.	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	2026-11-18 18:13:03.486766+00	COOPDESARROLLO Coopdesarrollo, S.C. de A.P. de R.L. de C.V.	8107c2178371a75ce4fb8e2a5c3d2e70e319a043f81fbe444e4c215e43b30e83	t
91	counterparty_version	91	Contraparte Operadora de Pagos Móviles México, S.A. de C.V.	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	2026-11-18 18:13:03.587852+00	TRANSFER Operadora de Pagos Móviles México, S.A. de C.V.	8107c2178371a75ce4fb8e2a5c3d2e70e319a043f81fbe444e4c215e43b30e83	t
93	counterparty_version	93	Contraparte Fondo de Garantía y Fomento para la Agricultura, Ganadería y Avicultura	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	2026-11-18 18:13:03.702299+00	FONDO (FIRA) Fondo de Garantía y Fomento para la Agricultura, Ganaderia y Avicultura	8107c2178371a75ce4fb8e2a5c3d2e70e319a043f81fbe444e4c215e43b30e83	t
74	counterparty_version	74	Contraparte Value, S.A. de C.V., Casa de Bolsa, Value Grupo Financiero	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	2026-11-18 18:13:02.54592+00	VALUE Value, S.A. de C.V., Casa de Bolsa, Value Grupo Financiero	8107c2178371a75ce4fb8e2a5c3d2e70e319a043f81fbe444e4c215e43b30e83	t
76	counterparty_version	76	Contraparte Solución Asea, S.A. de C.V., Sociedad Financiera Popular	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	2026-11-18 18:13:02.662718+00	CREDICAPITAL Solución Asea, S.A. de C.V., Sociedad Financiera Popular	8107c2178371a75ce4fb8e2a5c3d2e70e319a043f81fbe444e4c215e43b30e83	t
78	counterparty_version	78	Contraparte Fincomún Servicios Financieros, S.A. de C.V., Sociedad Financiera Popular	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	2026-11-18 18:13:02.834588+00	FINCOMUN Fincomún Servicios Financieros, S.A. de C.V., Sociedad Financiera Popular	8107c2178371a75ce4fb8e2a5c3d2e70e319a043f81fbe444e4c215e43b30e83	t
80	counterparty_version	80	Contraparte KLAR TECHNOLOGIES, S.A. DE C.V., Sociedad Financiera Popular	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	2026-11-18 18:13:02.938905+00	KLAR KLAR TECHNOLOGIES, S.A. DE C.V., Sociedad Financiera Popular	8107c2178371a75ce4fb8e2a5c3d2e70e319a043f81fbe444e4c215e43b30e83	t
82	counterparty_version	82	Contraparte Unagra, S.A. de C.V., Sociedad Financiera Popular	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	2026-11-18 18:13:03.049868+00	UNAGRA Unagra, S.A. de C.V., Sociedad Financiera Popular	8107c2178371a75ce4fb8e2a5c3d2e70e319a043f81fbe444e4c215e43b30e83	t
84	counterparty_version	84	Contraparte FINTOC, S.A. de C.V.	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	2026-11-18 18:13:03.155166+00	FINTOC FINTOC, S.A. de C.V.	8107c2178371a75ce4fb8e2a5c3d2e70e319a043f81fbe444e4c215e43b30e83	t
86	counterparty_version	86	Contraparte Transfer Directo México, S.A. de C.V.	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	2026-11-18 18:13:03.25965+00	TRANSFER DIRECT Transfer Directo México, S.A. de C.V.	8107c2178371a75ce4fb8e2a5c3d2e70e319a043f81fbe444e4c215e43b30e83	t
88	counterparty_version	88	Contraparte Caja de Ahorro de los Telefonistas, S.C. de A.P. de R.L. de C.V.	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	2026-11-18 18:13:03.423795+00	CAJA TELEFONIST Caja de Ahorro de los Telefonistas, S.C. de A.P. de R.L. de C.V.	8107c2178371a75ce4fb8e2a5c3d2e70e319a043f81fbe444e4c215e43b30e83	t
90	counterparty_version	90	Contraparte Caja Popular Cristóbal Colón, S.C. de R.L. de C.V.	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	2026-11-18 18:13:03.538594+00	CRISTOBAL COLON Caja Popular Cristóbal Colón, S.C. de R.L. de C.V.	8107c2178371a75ce4fb8e2a5c3d2e70e319a043f81fbe444e4c215e43b30e83	t
92	counterparty_version	92	Contraparte Profuturo Afore, S.A. de C.V.	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	2026-11-18 18:13:03.641894+00	PROFUTURO Profuturo Afore, S.A. de C.V.	8107c2178371a75ce4fb8e2a5c3d2e70e319a043f81fbe444e4c215e43b30e83	t
94	counterparty_version	94	Contraparte Indeval, S.A. de C.V. Institución para el Depósito de Valores	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	2026-11-18 18:13:03.761253+00	INDEVAL S.D. Indeval, S.A. de C.V. Institución para el Depósito de Valores	8107c2178371a75ce4fb8e2a5c3d2e70e319a043f81fbe444e4c215e43b30e83	t
95	counterparty_version	95	Contraparte Banco Bilbao Vizcaya Argentaria	https://docs.dlocal.com/docs/uruguay-payouts-v3	2026-11-18 18:13:21.610917+00	Banco Bilbao Vizcaya Argentaria	cc19044866e4d43c04bc47611f0fb751dd06ae9a31508df9c0013912dafb8d09	t
96	counterparty_version	96	Contraparte Banco de la Nación Argentina	https://docs.dlocal.com/docs/uruguay-payouts-v3	2026-11-18 18:13:21.717199+00	Banco de la Nación Argentina	cc19044866e4d43c04bc47611f0fb751dd06ae9a31508df9c0013912dafb8d09	t
97	counterparty_version	97	Contraparte Banco Hipotecario del Uruguay	https://docs.dlocal.com/docs/uruguay-payouts-v3	2026-11-18 18:13:21.822702+00	Banco Hipotecario del Uruguay	cc19044866e4d43c04bc47611f0fb751dd06ae9a31508df9c0013912dafb8d09	t
98	counterparty_version	98	Contraparte Banco ITAU	https://docs.dlocal.com/docs/uruguay-payouts-v3	2026-11-18 18:13:21.921149+00	Banco ITAU	cc19044866e4d43c04bc47611f0fb751dd06ae9a31508df9c0013912dafb8d09	t
99	counterparty_version	99	Contraparte Banco Santander	https://docs.dlocal.com/docs/uruguay-payouts-v3	2026-11-18 18:13:22.016532+00	Banco Santander	cc19044866e4d43c04bc47611f0fb751dd06ae9a31508df9c0013912dafb8d09	t
100	counterparty_version	100	Contraparte Banque Heritage	https://docs.dlocal.com/docs/uruguay-payouts-v3	2026-11-18 18:13:22.550115+00	Banque Heritage	cc19044866e4d43c04bc47611f0fb751dd06ae9a31508df9c0013912dafb8d09	t
101	counterparty_version	101	Contraparte Bapro	https://docs.dlocal.com/docs/uruguay-payouts-v3	2026-11-18 18:13:22.756591+00	Bapro	cc19044866e4d43c04bc47611f0fb751dd06ae9a31508df9c0013912dafb8d09	t
102	counterparty_version	102	Contraparte BROU - Banco de la República Oriental del Uruguay	https://docs.dlocal.com/docs/uruguay-payouts-v3	2026-11-18 18:13:22.976551+00	BROU - Banco de la República Oriental del Uruguay	cc19044866e4d43c04bc47611f0fb751dd06ae9a31508df9c0013912dafb8d09	t
103	counterparty_version	103	Contraparte Citibank N.A. Sucursal	https://docs.dlocal.com/docs/uruguay-payouts-v3	2026-11-18 18:13:23.117758+00	Citibank N.A. Sucursal	cc19044866e4d43c04bc47611f0fb751dd06ae9a31508df9c0013912dafb8d09	t
104	counterparty_version	104	Contraparte HSBC Bank	https://docs.dlocal.com/docs/uruguay-payouts-v3	2026-11-18 18:13:23.235069+00	HSBC Bank	cc19044866e4d43c04bc47611f0fb751dd06ae9a31508df9c0013912dafb8d09	t
105	counterparty_version	105	Contraparte Mi Dinero	https://docs.dlocal.com/docs/uruguay-payouts-v3	2026-11-18 18:13:23.355644+00	Mi Dinero	cc19044866e4d43c04bc47611f0fb751dd06ae9a31508df9c0013912dafb8d09	t
106	counterparty_version	106	Contraparte Oca Blue	https://docs.dlocal.com/docs/uruguay-payouts-v3	2026-11-18 18:13:23.433568+00	Oca Blue	cc19044866e4d43c04bc47611f0fb751dd06ae9a31508df9c0013912dafb8d09	t
107	counterparty_version	107	Contraparte Prex	https://docs.dlocal.com/docs/uruguay-payouts-v3	2026-11-18 18:13:23.513225+00	Prex	cc19044866e4d43c04bc47611f0fb751dd06ae9a31508df9c0013912dafb8d09	t
108	counterparty_version	108	Contraparte Redpagos	https://docs.dlocal.com/docs/uruguay-payouts-v3	2026-11-18 18:13:23.604441+00	Redpagos	cc19044866e4d43c04bc47611f0fb751dd06ae9a31508df9c0013912dafb8d09	t
109	counterparty_version	109	Contraparte Scotiabank	https://docs.dlocal.com/docs/uruguay-payouts-v3	2026-11-18 18:13:23.705006+00	Scotiabank	cc19044866e4d43c04bc47611f0fb751dd06ae9a31508df9c0013912dafb8d09	t
110	counterparty_version	110	Contraparte BROU	https://docs.dlocal.com/docs/uruguay-payouts-v3	2026-11-18 18:13:23.781253+00	BROU - Banco de la República Oriental del Uruguay	cc19044866e4d43c04bc47611f0fb751dd06ae9a31508df9c0013912dafb8d09	t
111	counterparty_version	111	Contraparte BHU	https://docs.dlocal.com/docs/uruguay-payouts-v3	2026-11-18 18:13:23.87298+00	BHU	cc19044866e4d43c04bc47611f0fb751dd06ae9a31508df9c0013912dafb8d09	t
112	counterparty_version	112	Contraparte Itau	https://docs.dlocal.com/docs/uruguay-payouts-v3	2026-11-18 18:13:23.952455+00	Banco ITAU	cc19044866e4d43c04bc47611f0fb751dd06ae9a31508df9c0013912dafb8d09	t
113	counterparty_version	113	Contraparte Santander	https://docs.dlocal.com/docs/uruguay-payouts-v3	2026-11-18 18:13:24.029724+00	Banco Santander	cc19044866e4d43c04bc47611f0fb751dd06ae9a31508df9c0013912dafb8d09	t
114	counterparty_version	114	Contraparte Heritage	https://docs.dlocal.com/docs/uruguay-payouts-v3	2026-11-18 18:13:24.137999+00	Banque Heritage	cc19044866e4d43c04bc47611f0fb751dd06ae9a31508df9c0013912dafb8d09	t
115	counterparty_version	115	Contraparte Citibank	https://docs.dlocal.com/docs/uruguay-payouts-v3	2026-11-18 18:13:24.224344+00	Citibank N.A. Sucursal	cc19044866e4d43c04bc47611f0fb751dd06ae9a31508df9c0013912dafb8d09	t
116	counterparty_version	116	Contraparte HSBC	https://docs.dlocal.com/docs/uruguay-payouts-v3	2026-11-18 18:13:24.307588+00	HSBC Bank	cc19044866e4d43c04bc47611f0fb751dd06ae9a31508df9c0013912dafb8d09	t
117	counterparty_version	117	Contraparte Nacion	https://docs.dlocal.com/docs/uruguay-payouts-v3	2026-11-18 18:13:24.389222+00	Banco de la Nación Argentina	cc19044866e4d43c04bc47611f0fb751dd06ae9a31508df9c0013912dafb8d09	t
118	counterparty_version	118	Contraparte BBVA	https://docs.dlocal.com/docs/uruguay-payouts-v3	2026-11-18 18:13:24.478391+00	Banco Bilbao Vizcaya Argentaria	cc19044866e4d43c04bc47611f0fb751dd06ae9a31508df9c0013912dafb8d09	t
119	counterparty_version	119	Contraparte Banco de la República Oriental del Uruguay	https://www.bcu.gub.uy/Servicios-Financieros-SSF/Paginas/bancos_Instituciones_Lst.aspx	2026-11-18 18:14:14.857973+00	BANCO DE LA REPUBLICA ORIENTAL DEL URUGUAY	efb7b9dcacdc8c32276d66ec5b97686519cead7821b348666355c943e63e2fe3	t
120	counterparty_version	120	Contraparte Banco Hipotecario del Uruguay	https://www.bcu.gub.uy/Servicios-Financieros-SSF/Paginas/bancos_Instituciones_Lst.aspx	2026-11-18 18:14:14.898677+00	BANCO HIPOTECARIO DEL URUGUAY	efb7b9dcacdc8c32276d66ec5b97686519cead7821b348666355c943e63e2fe3	t
121	counterparty_version	121	Contraparte Banco BANDES Uruguay S.A.	https://www.bcu.gub.uy/Servicios-Financieros-SSF/Paginas/bancos_Instituciones_Lst.aspx	2026-11-18 18:14:14.970444+00	BANCO BANDES URUGUAY S.A.	efb7b9dcacdc8c32276d66ec5b97686519cead7821b348666355c943e63e2fe3	t
122	counterparty_version	122	Contraparte Banco Bilbao Vizcaya Argentaria Uruguay S.A.	https://www.bcu.gub.uy/Servicios-Financieros-SSF/Paginas/bancos_Instituciones_Lst.aspx	2026-11-18 18:14:15.018186+00	BANCO BILBAO VIZCAYA ARGENTARIA URUGUAY S.A.	efb7b9dcacdc8c32276d66ec5b97686519cead7821b348666355c943e63e2fe3	t
123	counterparty_version	123	Contraparte Banco BTG Pactual Uruguay S.A.	https://www.bcu.gub.uy/Servicios-Financieros-SSF/Paginas/bancos_Instituciones_Lst.aspx	2026-11-18 18:14:15.108146+00	Banco BTG Pactual Uruguay S.A.	efb7b9dcacdc8c32276d66ec5b97686519cead7821b348666355c943e63e2fe3	t
124	counterparty_version	124	Contraparte Banco de la Nación Argentina (Sucursal Uruguay)	https://www.bcu.gub.uy/Servicios-Financieros-SSF/Paginas/bancos_Instituciones_Lst.aspx	2026-11-18 18:14:15.198485+00	BANCO DE LA NACION ARGENTINA (Sucursal Uruguay)	efb7b9dcacdc8c32276d66ec5b97686519cead7821b348666355c943e63e2fe3	t
125	counterparty_version	125	Contraparte Banco Itaú Uruguay S.A.	https://www.bcu.gub.uy/Servicios-Financieros-SSF/Paginas/bancos_Instituciones_Lst.aspx	2026-11-18 18:14:15.25542+00	BANCO ITAU URUGUAY S.A.	efb7b9dcacdc8c32276d66ec5b97686519cead7821b348666355c943e63e2fe3	t
126	counterparty_version	126	Contraparte Banco Santander S.A.	https://www.bcu.gub.uy/Servicios-Financieros-SSF/Paginas/bancos_Instituciones_Lst.aspx	2026-11-18 18:14:15.344468+00	BANCO SANTANDER S.A.	efb7b9dcacdc8c32276d66ec5b97686519cead7821b348666355c943e63e2fe3	t
127	counterparty_version	127	Contraparte Banque Heritage (Uruguay) S.A.	https://www.bcu.gub.uy/Servicios-Financieros-SSF/Paginas/bancos_Instituciones_Lst.aspx	2026-11-18 18:14:15.443733+00	BANQUE HERITAGE (URUGUAY) S.A.	efb7b9dcacdc8c32276d66ec5b97686519cead7821b348666355c943e63e2fe3	t
128	counterparty_version	128	Contraparte Citibank N.A. (Sucursal Uruguay)	https://www.bcu.gub.uy/Servicios-Financieros-SSF/Paginas/bancos_Instituciones_Lst.aspx	2026-11-18 18:14:15.558058+00	CITIBANK N.A. (SUCURSAL URUGUAY)	efb7b9dcacdc8c32276d66ec5b97686519cead7821b348666355c943e63e2fe3	t
129	counterparty_version	129	Contraparte Scotiabank Uruguay S.A.	https://www.bcu.gub.uy/Servicios-Financieros-SSF/Paginas/bancos_Instituciones_Lst.aspx	2026-11-18 18:14:15.608568+00	SCOTIABANK URUGUAY S.A.	efb7b9dcacdc8c32276d66ec5b97686519cead7821b348666355c943e63e2fe3	t
130	counterparty_version	130	Contraparte Citi	https://www.citibank.com/icg/sa/latam/uruguay/cash-management/assets/docs/pagos.pdf	2026-11-18 18:16:37.266713+00	Traslada el proceso de pago de proveedores a Citi	03aefa0958d008556008f9ccd0265d5691ce88aa87863d2718a763aafa7e0105	t
131	counterparty_version	131	Contraparte SAP	https://www.citibank.com/icg/sa/latam/uruguay/cash-management/assets/docs/pagos.pdf	2026-11-18 18:16:37.418765+00	En el caso de contar con SAP, Citi le ofrece una herramienta para acelerar el proceso de integración (ERP Integrator)	03aefa0958d008556008f9ccd0265d5691ce88aa87863d2718a763aafa7e0105	t
132	counterparty_version	132	Contraparte BBVA México	https://www.bbva.mx/empresas/banca-electronica-y-canales/host-to-host.html	2026-11-18 18:32:50.97759+00	BBVA México, S.A., Institución de Banca Múltiple, Grupo Financiero BBVA México	2d0f94c2a10a1fb3a3ea29e810ad2b36cde7fa33ccae961a6ecc863025cb8f3c	t
133	channel_version	1	Canal sftp para BBVA México	https://www.bbva.mx/empresas/banca-electronica-y-canales/host-to-host.html	2026-11-18 18:32:51.259273+00	la conectividad mediante protocolos SFTP, WWSS, HTTPS, FTPS	2d0f94c2a10a1fb3a3ea29e810ad2b36cde7fa33ccae961a6ecc863025cb8f3c	t
134	counterparty_version	133	Contraparte Citi	https://www.citibank.com/icg/sa/latam/uruguay/cash-management/assets/docs/pagos.pdf	2026-11-18 18:33:00.139354+00	Citi	03aefa0958d008556008f9ccd0265d5691ce88aa87863d2718a763aafa7e0105	t
135	channel_version	2	Canal sftp para Citi	https://www.citibank.com/icg/sa/latam/uruguay/cash-management/assets/docs/pagos.pdf	2026-11-18 18:33:00.584414+00	Módulo de CitiDirect para transmitir archivos en forma automática a través de un ambiente seguro eliminando la intervención manual	03aefa0958d008556008f9ccd0265d5691ce88aa87863d2718a763aafa7e0105	t
136	counterparty_version	134	Contraparte Banco Sabadell, S.A., Institución de Banca Múltiple	https://conocimiento.blob.core.windows.net/conocimiento/2019/APPS/Componentes/CartasTecnicas/Carta_Tecnica_Componentes_501.pdf	2026-11-18 18:33:09.040765+00	Banco Sabadell, S.A., Institución de Banca Múltiple.	3e33c43ec6fba4ff263be3926c191290d8126d6e6fd7caa1daef23aaa7dfe5d0	t
137	counterparty_version	135	Contraparte CONTPAQi® Contabilidad	https://conocimiento.blob.core.windows.net/conocimiento/2019/APPS/Componentes/CartasTecnicas/Carta_Tecnica_Componentes_501.pdf	2026-11-18 18:33:10.447145+00	CONTPAQi® Contabilidad	3e33c43ec6fba4ff263be3926c191290d8126d6e6fd7caa1daef23aaa7dfe5d0	t
138	counterparty_version	136	Contraparte CONTPAQi® Bancos	https://conocimiento.blob.core.windows.net/conocimiento/2019/APPS/Componentes/CartasTecnicas/Carta_Tecnica_Componentes_501.pdf	2026-11-18 18:33:11.240932+00	CONTPAQi® Bancos	3e33c43ec6fba4ff263be3926c191290d8126d6e6fd7caa1daef23aaa7dfe5d0	t
139	counterparty_version	137	Contraparte CONTPAQi® Nóminas	https://conocimiento.blob.core.windows.net/conocimiento/2019/APPS/Componentes/CartasTecnicas/Carta_Tecnica_Componentes_501.pdf	2026-11-18 18:33:12.518919+00	CONTPAQi® Nóminas	3e33c43ec6fba4ff263be3926c191290d8126d6e6fd7caa1daef23aaa7dfe5d0	t
140	counterparty_version	138	Contraparte CONTPAQi® Comercial Premium	https://conocimiento.blob.core.windows.net/conocimiento/2019/APPS/Componentes/CartasTecnicas/Carta_Tecnica_Componentes_501.pdf	2026-11-18 18:33:14.634656+00	CONTPAQi® Comercial Premium	3e33c43ec6fba4ff263be3926c191290d8126d6e6fd7caa1daef23aaa7dfe5d0	t
169	counterparty_version	162	Contraparte Aspel	https://iconet.com.mx/descarga-gratis-todos-los-layouts-de-los-sistemas-aspel-ahora-mismo/	2026-11-19 19:25:44.781325+00	sistemas Aspel	3f955879cf911733570a36439f553f53d7d8e1200ef878ee0964599a329ed644	t
141	counterparty_version	139	Contraparte CONTPAQi® XML en línea	https://conocimiento.blob.core.windows.net/conocimiento/2019/APPS/Componentes/CartasTecnicas/Carta_Tecnica_Componentes_501.pdf	2026-11-18 18:33:17.541759+00	CONTPAQi® XML en línea +	3e33c43ec6fba4ff263be3926c191290d8126d6e6fd7caa1daef23aaa7dfe5d0	t
142	counterparty_version	140	Contraparte Aspel SAE	https://saeportaldeclientes.aspel.com.mx/wp-content/uploads/2023/06/S023_Abrir_bases_de_datos_Aspel_SAE_80.pdf	2026-11-19 14:39:25.195727+00	Aspel SAE 8.0	50135ea45503cae09ae89ee3f7e93d9c5808ca08bad7a5c84bd0ad6c4d3ffd72	t
143	channel_version	3	Canal db para Aspel SAE	https://assets-latam-mx-wp-pd-cmhfg3g8dja4gaad.a03.azurefd.net/wordpress/2025/04/ficha-tecnica-prod.pdf	2026-11-19 14:39:33.180892+00	integrarse con la base de datos de Aspel SAE	205b94103aa562bd082ce9bbeb380234270b2a10026f304e2ddd71ecdd763eb5	t
144	counterparty_version	141	Contraparte Alegra	https://developer.alegra.com/reference/autenticaci%C3%B3n	2026-11-19 14:40:02.060596+00	Ingresar a aplicación Alegra	3f268c14f5fed543669baf104628f6d5c98fb29b3f7ef7168a85d8b9f42eedc6	t
145	channel_version	4	Canal api para Alegra	https://developer.alegra.com/reference/autenticaci%C3%B3n	2026-11-19 14:40:02.18606+00	El API de Alegra utiliza Basic Access como método de autenticación.	3f268c14f5fed543669baf104628f6d5c98fb29b3f7ef7168a85d8b9f42eedc6	t
146	counterparty_version	142	Contraparte Banco Central del Uruguay (BCU)	https://www.gub.uy/tramites/solicitud-informacion-contable-instituciones	2026-11-19 14:51:11.15905+00	Banco Central del Uruguay	065665f05e92e614848aec43bc35cb87e8888e902905722140f2155e071d99b4	t
147	channel_version	5	Canal email para Banco Central del Uruguay (BCU)	https://www.gub.uy/tramites/solicitud-informacion-contable-instituciones	2026-11-19 14:51:11.247825+00	serán enviados a través de correo electrónico	065665f05e92e614848aec43bc35cb87e8888e902905722140f2155e071d99b4	t
148	counterparty_version	143	Contraparte Créditos Directos	https://prometeoapi.com/llms.txt	2026-11-19 14:51:26.074746+00	Créditos Directos	5d9a053ac1180bcb2858e2d2b9855cde36ca6843349aa3a6f4fd2cf7030c55bf	t
149	counterparty_version	144	Contraparte CobrosWAP	https://prometeoapi.com/llms.txt	2026-11-19 14:51:26.183129+00	CobrosWAP	5d9a053ac1180bcb2858e2d2b9855cde36ca6843349aa3a6f4fd2cf7030c55bf	t
150	channel_version	6	Canal api API (especificación mx-fintoc-movements-v1)	https://docs.fintoc.com/api/movements-api/movements/movements-list.md	2026-11-19 17:41:44.371487+00	GET /v1/accounts/{id}/movements	c8f3ab52249b0f599172bcc24a7efad4abe184dda2d05123081e37cf0d486a60	t
151	counterparty_version	145	Contraparte Banco Itaú	https://www.itaulinkempresa.com.uy/ilestatic/manual/Formato_Upload_IEmpresa.pdf	2026-11-19 19:24:52.180704+00	Banco Itaú	4f35cbec7cc99e11e63c1aa79152908be59e9dfd12e80c6d4856936282d5ed5b	t
152	channel_version	7	Canal sftp para Banco Itaú	https://www.itaulinkempresa.com.uy/ilestatic/manual/Formato_Upload_IEmpresa.pdf	2026-11-19 19:24:52.319304+00	PARA CARGA EN FORMA AUTOMÁTICA	4f35cbec7cc99e11e63c1aa79152908be59e9dfd12e80c6d4856936282d5ed5b	t
153	counterparty_version	146	Contraparte Banco Bandes Uruguay S.A.	https://www.itaulinkempresa.com.uy/ilestatic/manual/Formato_Upload_IEmpresa.pdf	2026-11-19 19:24:52.408446+00	Banco Bandes Uruguay S.A.	4f35cbec7cc99e11e63c1aa79152908be59e9dfd12e80c6d4856936282d5ed5b	t
154	counterparty_version	147	Contraparte Citibank N.A. Sucursal Uruguay	https://www.itaulinkempresa.com.uy/ilestatic/manual/Formato_Upload_IEmpresa.pdf	2026-11-19 19:24:52.500697+00	Citibank N.A. Sucursal Uruguay	4f35cbec7cc99e11e63c1aa79152908be59e9dfd12e80c6d4856936282d5ed5b	t
155	counterparty_version	148	Contraparte HSBC Bank (Uruguay) S.A.	https://www.itaulinkempresa.com.uy/ilestatic/manual/Formato_Upload_IEmpresa.pdf	2026-11-19 19:24:52.621462+00	HSBC Bank (Uruguay) S.A.	4f35cbec7cc99e11e63c1aa79152908be59e9dfd12e80c6d4856936282d5ed5b	t
156	counterparty_version	149	Contraparte Banco de la Nación Argentina	https://www.itaulinkempresa.com.uy/ilestatic/manual/Formato_Upload_IEmpresa.pdf	2026-11-19 19:24:52.698646+00	Banco de la Nación Argentina	4f35cbec7cc99e11e63c1aa79152908be59e9dfd12e80c6d4856936282d5ed5b	t
157	counterparty_version	150	Contraparte Banco de la República Oriental del Uruguay (BROU)	https://www.brou.com.uy/documents/20182/135410/formato-proveedores.pdf/1ee4968f-e7c1-4cdd-b31f-85d17b1b5d15	2026-11-19 19:25:05.249406+00	BANCO DE LA REPUBLICA ORIENTAL DEL URUGUAY	b198949defa49c4e259030271e4213277627c3dfcfe59adcb00dcb2579b0c7ee	t
158	counterparty_version	151	Contraparte BBVA	https://www.brou.com.uy/documents/20182/135410/formato-proveedores.pdf/1ee4968f-e7c1-4cdd-b31f-85d17b1b5d15	2026-11-19 19:25:05.342313+00	BBVA	b198949defa49c4e259030271e4213277627c3dfcfe59adcb00dcb2579b0c7ee	t
159	counterparty_version	152	Contraparte Scotiabank	https://www.brou.com.uy/documents/20182/135410/formato-proveedores.pdf/1ee4968f-e7c1-4cdd-b31f-85d17b1b5d15	2026-11-19 19:25:05.441154+00	SCOTIABANK	b198949defa49c4e259030271e4213277627c3dfcfe59adcb00dcb2579b0c7ee	t
160	counterparty_version	153	Contraparte Heritage	https://www.brou.com.uy/documents/20182/135410/formato-proveedores.pdf/1ee4968f-e7c1-4cdd-b31f-85d17b1b5d15	2026-11-19 19:25:05.556328+00	HERITAGE	b198949defa49c4e259030271e4213277627c3dfcfe59adcb00dcb2579b0c7ee	t
161	counterparty_version	154	Contraparte Santander	https://www.brou.com.uy/documents/20182/135410/formato-proveedores.pdf/1ee4968f-e7c1-4cdd-b31f-85d17b1b5d15	2026-11-19 19:25:05.609609+00	SANTANDER	b198949defa49c4e259030271e4213277627c3dfcfe59adcb00dcb2579b0c7ee	t
162	counterparty_version	155	Contraparte BHU	https://www.brou.com.uy/documents/20182/135410/formato-proveedores.pdf/1ee4968f-e7c1-4cdd-b31f-85d17b1b5d15	2026-11-19 19:25:05.689092+00	BHU	b198949defa49c4e259030271e4213277627c3dfcfe59adcb00dcb2579b0c7ee	t
163	counterparty_version	156	Contraparte Provincia CF BAPRO	https://www.brou.com.uy/documents/20182/135410/formato-proveedores.pdf/1ee4968f-e7c1-4cdd-b31f-85d17b1b5d15	2026-11-19 19:25:05.827645+00	Provincia CF BAPRO	b198949defa49c4e259030271e4213277627c3dfcfe59adcb00dcb2579b0c7ee	t
164	counterparty_version	157	Contraparte Itaú	https://www.brou.com.uy/documents/20182/135410/formato-proveedores.pdf/1ee4968f-e7c1-4cdd-b31f-85d17b1b5d15	2026-11-19 19:25:05.908158+00	ITAU	b198949defa49c4e259030271e4213277627c3dfcfe59adcb00dcb2579b0c7ee	t
165	counterparty_version	158	Contraparte Banco Bandes Uruguay	https://www.brou.com.uy/documents/20182/135410/formato-proveedores.pdf/1ee4968f-e7c1-4cdd-b31f-85d17b1b5d15	2026-11-19 19:25:05.988471+00	BANCO BANDES UY	b198949defa49c4e259030271e4213277627c3dfcfe59adcb00dcb2579b0c7ee	t
166	counterparty_version	159	Contraparte Citi	https://www.brou.com.uy/documents/20182/135410/formato-proveedores.pdf/1ee4968f-e7c1-4cdd-b31f-85d17b1b5d15	2026-11-19 19:25:06.069408+00	CITI	b198949defa49c4e259030271e4213277627c3dfcfe59adcb00dcb2579b0c7ee	t
167	counterparty_version	160	Contraparte CONTPAQi Bancos®	https://www.contpaqi.com/publicaciones/contabilidad/evita-la-captura-manual-de-cargas-masivas-de-documentos-bancarios	2026-11-19 19:25:20.280424+00	CONTPAQi Bancos®	e9f845dba15916e497b5254673833209686b23e234cf24e737df04e8c63ff2c7	t
168	counterparty_version	161	Contraparte Banorte	https://www.contpaqi.com/publicaciones/contabilidad/evita-la-captura-manual-de-cargas-masivas-de-documentos-bancarios	2026-11-19 19:25:20.380808+00	Colaboración Banorte	e9f845dba15916e497b5254673833209686b23e234cf24e737df04e8c63ff2c7	t
170	counterparty_version	163	Contraparte Aspel COI	https://iconet.com.mx/descarga-gratis-todos-los-layouts-de-los-sistemas-aspel-ahora-mismo/	2026-11-19 19:25:44.957591+00	ASPEL COI	3f955879cf911733570a36439f553f53d7d8e1200ef878ee0964599a329ed644	t
171	counterparty_version	164	Contraparte Aspel NOI	https://iconet.com.mx/descarga-gratis-todos-los-layouts-de-los-sistemas-aspel-ahora-mismo/	2026-11-19 19:25:45.084428+00	ASPEL NOI	3f955879cf911733570a36439f553f53d7d8e1200ef878ee0964599a329ed644	t
172	counterparty_version	165	Contraparte Aspel BANCO	https://iconet.com.mx/descarga-gratis-todos-los-layouts-de-los-sistemas-aspel-ahora-mismo/	2026-11-19 19:25:45.212044+00	ASPEL BANCO	3f955879cf911733570a36439f553f53d7d8e1200ef878ee0964599a329ed644	t
173	counterparty_version	166	Contraparte Aspel CAJA	https://iconet.com.mx/descarga-gratis-todos-los-layouts-de-los-sistemas-aspel-ahora-mismo/	2026-11-19 19:25:45.350862+00	ASPEL CAJA	3f955879cf911733570a36439f553f53d7d8e1200ef878ee0964599a329ed644	t
174	counterparty_version	167	Contraparte Aspel PROD	https://iconet.com.mx/descarga-gratis-todos-los-layouts-de-los-sistemas-aspel-ahora-mismo/	2026-11-19 19:25:45.503099+00	ASPEL PROD	3f955879cf911733570a36439f553f53d7d8e1200ef878ee0964599a329ed644	t
175	counterparty_version	168	Contraparte Aspel FACTURE	https://iconet.com.mx/descarga-gratis-todos-los-layouts-de-los-sistemas-aspel-ahora-mismo/	2026-11-19 19:25:45.664955+00	ASPEL FACTURE	3f955879cf911733570a36439f553f53d7d8e1200ef878ee0964599a329ed644	t
176	counterparty_version	169	Contraparte Aspel ADM	https://iconet.com.mx/descarga-gratis-todos-los-layouts-de-los-sistemas-aspel-ahora-mismo/	2026-11-19 19:25:45.79125+00	ASPEL ADM	3f955879cf911733570a36439f553f53d7d8e1200ef878ee0964599a329ed644	t
177	counterparty_version	170	Contraparte Aspel SIIGO Nube	https://iconet.com.mx/descarga-gratis-todos-los-layouts-de-los-sistemas-aspel-ahora-mismo/	2026-11-19 19:25:45.919237+00	ASPEL SIIGO NUBE	3f955879cf911733570a36439f553f53d7d8e1200ef878ee0964599a329ed644	t
178	counterparty_version	171	Contraparte Siigo Fiscal	https://iconet.com.mx/descarga-gratis-todos-los-layouts-de-los-sistemas-aspel-ahora-mismo/	2026-11-19 19:25:46.064859+00	SIIGO FISCAL	3f955879cf911733570a36439f553f53d7d8e1200ef878ee0964599a329ed644	t
179	counterparty_version	172	Contraparte BBVA México (Bancomer)	https://iconet.com.mx/descarga-gratis-todos-los-layouts-de-los-sistemas-aspel-ahora-mismo/	2026-11-19 19:25:46.218951+00	Bancomer / BBVA	3f955879cf911733570a36439f553f53d7d8e1200ef878ee0964599a329ed644	t
180	channel_version	8	Canal sftp para Banco Itaú	https://www.itaulinkempresa.com.uy/ilestatic/manual/Formato_Upload_IEmpresa.pdf	2026-11-19 19:35:20.005151+00	PARA CARGA EN FORMA AUTOMÁTICA	4f35cbec7cc99e11e63c1aa79152908be59e9dfd12e80c6d4856936282d5ed5b	t
181	counterparty_version	173	Contraparte Mi Dinero	https://docs.dlocal.com/docs/uruguay-payouts-v3	2026-11-19 20:28:25.687798+00	Mi Dinero	cc19044866e4d43c04bc47611f0fb751dd06ae9a31508df9c0013912dafb8d09	t
182	counterparty_version	174	Contraparte Oca Blue	https://docs.dlocal.com/docs/uruguay-payouts-v3	2026-11-19 20:28:25.687798+00	Oca Blue	cc19044866e4d43c04bc47611f0fb751dd06ae9a31508df9c0013912dafb8d09	t
183	counterparty_version	175	Contraparte Prex	https://docs.dlocal.com/docs/uruguay-payouts-v3	2026-11-19 20:28:25.687798+00	Prex	cc19044866e4d43c04bc47611f0fb751dd06ae9a31508df9c0013912dafb8d09	t
184	counterparty_version	176	Contraparte Aspel SIIGO Nube	https://iconet.com.mx/descarga-gratis-todos-los-layouts-de-los-sistemas-aspel-ahora-mismo/	2026-11-19 20:28:25.687798+00	ASPEL SIIGO NUBE	3f955879cf911733570a36439f553f53d7d8e1200ef878ee0964599a329ed644	t
185	counterparty_version	177	Contraparte Aspel SIIGO Nube	https://iconet.com.mx/descarga-gratis-todos-los-layouts-de-los-sistemas-aspel-ahora-mismo/	2026-11-19 20:30:11.214228+00	ASPEL SIIGO NUBE	3f955879cf911733570a36439f553f53d7d8e1200ef878ee0964599a329ed644	t
186	counterparty_version	178	Contraparte ABITAB	https://www.gub.uy/direccion-general-impositiva/guia-ingreso-facturacion-electronica	2026-11-20 17:52:31.921437+00	Red de Cobranzas ABITAB	1d21f2682a0628995280d5cbead12832dc284719a82bfd4c97b25c614bf7807f	t
187	counterparty_version	179	Contraparte MERCADO PAGO W	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	2026-11-20 17:53:19.055765+00	MERCADO PAGO W MercadoLibre, S.A. de C.V., Institución de Fondos de Pago Electrónico	8107c2178371a75ce4fb8e2a5c3d2e70e319a043f81fbe444e4c215e43b30e83	t
188	counterparty_version	180	Contraparte MEXPAGO	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	2026-11-20 17:53:19.099879+00	MEXPAGO MexPago Transacciones, S.A.P.I. de C.V., Institución de Fondos de Pago Electrónico	8107c2178371a75ce4fb8e2a5c3d2e70e319a043f81fbe444e4c215e43b30e83	t
189	counterparty_version	181	Contraparte NVIO	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	2026-11-20 17:53:19.143171+00	NVIO NVIO Pagos México, S.A.P.I. de C.V., Institución de Fondos de Pago Electrónico	8107c2178371a75ce4fb8e2a5c3d2e70e319a043f81fbe444e4c215e43b30e83	t
190	counterparty_version	182	Contraparte PEIBO	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	2026-11-20 17:53:19.184199+00	PEIBO Peibo Fintech, S.A.P.I. de C.V., Institución de Fondos de Pago Electrónico	8107c2178371a75ce4fb8e2a5c3d2e70e319a043f81fbe444e4c215e43b30e83	t
191	counterparty_version	183	Contraparte PPBALANCEMX	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	2026-11-20 17:53:19.230648+00	PPBALANCEMX PayPal Payments México, S.A.P.I. de C.V., Institución de Fondos de Pago Electrónico	8107c2178371a75ce4fb8e2a5c3d2e70e319a043f81fbe444e4c215e43b30e83	t
192	counterparty_version	184	Contraparte SPIN BY OXXO	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	2026-11-20 17:53:19.283046+00	SPIN BY OXXO Compropago, S.A. de C.V., Institución de Fondos de Pago Electrónico	8107c2178371a75ce4fb8e2a5c3d2e70e319a043f81fbe444e4c215e43b30e83	t
193	counterparty_version	185	Contraparte STP	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	2026-11-20 17:53:19.331342+00	STP Sistema de Transferencias y Pagos STP, S.A. de C.V., Institución de Fondos de Pago Electrónico	8107c2178371a75ce4fb8e2a5c3d2e70e319a043f81fbe444e4c215e43b30e83	t
194	counterparty_version	186	Contraparte ALTOR	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	2026-11-20 17:53:19.379552+00	ALTOR Altor Casa de Bolsa, S.A. de C.V.	8107c2178371a75ce4fb8e2a5c3d2e70e319a043f81fbe444e4c215e43b30e83	t
195	counterparty_version	187	Contraparte FINAMEX	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	2026-11-20 17:53:19.431484+00	FINAMEX Casa de Bolsa Finamex, S.A.B. de C.V.	8107c2178371a75ce4fb8e2a5c3d2e70e319a043f81fbe444e4c215e43b30e83	t
196	counterparty_version	188	Contraparte GBM	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	2026-11-20 17:53:19.478473+00	GBM Grupo Bursátil Mexicano, S.A. de C.V., Casa de Bolsa	8107c2178371a75ce4fb8e2a5c3d2e70e319a043f81fbe444e4c215e43b30e83	t
197	counterparty_version	189	Contraparte KUSPIT	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	2026-11-20 17:53:19.528296+00	KUSPIT Kuspit Casa de Bolsa, S.A. de C.V.	8107c2178371a75ce4fb8e2a5c3d2e70e319a043f81fbe444e4c215e43b30e83	t
198	counterparty_version	190	Contraparte MASARI	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	2026-11-20 17:53:19.577567+00	MASARI Masari Casa de Bolsa, S.A.	8107c2178371a75ce4fb8e2a5c3d2e70e319a043f81fbe444e4c215e43b30e83	t
199	counterparty_version	191	Contraparte MONEXCB	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	2026-11-20 17:53:19.625881+00	MONEXCB Monex Casa de Bolsa, S.A. de C.V.	8107c2178371a75ce4fb8e2a5c3d2e70e319a043f81fbe444e4c215e43b30e83	t
200	counterparty_version	192	Contraparte TRF	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	2026-11-20 17:53:19.671181+00	TRF TRF Casa de Bolsa, S.A. de C.V.	8107c2178371a75ce4fb8e2a5c3d2e70e319a043f81fbe444e4c215e43b30e83	t
201	counterparty_version	193	Contraparte VALMEX	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	2026-11-20 17:53:19.715056+00	VALMEX Valores Mexicanos Casa de Bolsa, S.A. de C.V.	8107c2178371a75ce4fb8e2a5c3d2e70e319a043f81fbe444e4c215e43b30e83	t
202	counterparty_version	194	Contraparte VALUE	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	2026-11-20 17:53:19.764179+00	VALUE Value, S.A. de C.V., Casa de Bolsa, Value Grupo Financiero	8107c2178371a75ce4fb8e2a5c3d2e70e319a043f81fbe444e4c215e43b30e83	t
203	counterparty_version	195	Contraparte ASP INTEGRA OPC	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	2026-11-20 17:53:19.815284+00	ASP INTEGRA OPC Opciones Empresariales del Noreste, S.A. de C.V., Sociedad Financiera Popular	8107c2178371a75ce4fb8e2a5c3d2e70e319a043f81fbe444e4c215e43b30e83	t
204	counterparty_version	196	Contraparte CREDICAPITAL	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	2026-11-20 17:53:19.862495+00	CREDICAPITAL Solución Asea, S.A. de C.V., Sociedad Financiera Popular	8107c2178371a75ce4fb8e2a5c3d2e70e319a043f81fbe444e4c215e43b30e83	t
205	counterparty_version	197	Contraparte CREDICLUB	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	2026-11-20 17:53:19.915174+00	CREDICLUB Crediclub, S.A. de C.V., Sociedad Financiera Popular	8107c2178371a75ce4fb8e2a5c3d2e70e319a043f81fbe444e4c215e43b30e83	t
206	counterparty_version	198	Contraparte FINCOMUN	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	2026-11-20 17:53:19.959022+00	FINCOMUN Fincomún Servicios Financieros, S.A. de C.V., Sociedad Financiera Popular	8107c2178371a75ce4fb8e2a5c3d2e70e319a043f81fbe444e4c215e43b30e83	t
207	counterparty_version	199	Contraparte FONDEADORA	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	2026-11-20 17:53:20.006671+00	FONDEADORA Fondea Technologies, S.A. de C.V., Sociedad Financiera Popular	8107c2178371a75ce4fb8e2a5c3d2e70e319a043f81fbe444e4c215e43b30e83	t
208	counterparty_version	200	Contraparte KLAR	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	2026-11-20 17:53:20.056178+00	KLAR KLAR TECHNOLOGIES, S.A. DE C.V., Sociedad Financiera Popular	8107c2178371a75ce4fb8e2a5c3d2e70e319a043f81fbe444e4c215e43b30e83	t
209	counterparty_version	201	Contraparte LIBERTAD	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	2026-11-20 17:53:20.103761+00	LIBERTAD Libertad Servicios Financieros, S.A. de C.V., Sociedad Financiera Popular	8107c2178371a75ce4fb8e2a5c3d2e70e319a043f81fbe444e4c215e43b30e83	t
210	counterparty_version	202	Contraparte UNAGRA	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	2026-11-20 17:53:20.154213+00	UNAGRA Unagra, S.A. de C.V., Sociedad Financiera Popular	8107c2178371a75ce4fb8e2a5c3d2e70e319a043f81fbe444e4c215e43b30e83	t
211	counterparty_version	203	Contraparte FINCO PAY	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	2026-11-20 17:53:20.188023+00	FINCO PAY FINCO PAY, S.A. de C.V.	8107c2178371a75ce4fb8e2a5c3d2e70e319a043f81fbe444e4c215e43b30e83	t
212	counterparty_version	204	Contraparte FINTOC	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	2026-11-20 17:53:20.223218+00	FINTOC FINTOC, S.A. de C.V.	8107c2178371a75ce4fb8e2a5c3d2e70e319a043f81fbe444e4c215e43b30e83	t
213	counterparty_version	205	Contraparte TESORED	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	2026-11-20 17:53:20.273224+00	TESORED Cobre Technology, S.A. de C.V.	8107c2178371a75ce4fb8e2a5c3d2e70e319a043f81fbe444e4c215e43b30e83	t
214	counterparty_version	206	Contraparte TRANSFER DIRECT	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	2026-11-20 17:53:20.320981+00	TRANSFER DIRECT Transfer Directo México, S.A. de C.V.	8107c2178371a75ce4fb8e2a5c3d2e70e319a043f81fbe444e4c215e43b30e83	t
215	counterparty_version	207	Contraparte CAJA POP MEXICA	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	2026-11-20 17:53:20.362883+00	CAJA POP MEXICA Caja Popular Mexicana, S.C. de A.P. de R.L. de C.V.	8107c2178371a75ce4fb8e2a5c3d2e70e319a043f81fbe444e4c215e43b30e83	t
216	counterparty_version	208	Contraparte CAJA TELEFONIST	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	2026-11-20 17:53:20.40533+00	CAJA TELEFONIST Caja de Ahorro de los Telefonistas, S.C. de A.P. de R.L. de C.V.	8107c2178371a75ce4fb8e2a5c3d2e70e319a043f81fbe444e4c215e43b30e83	t
217	counterparty_version	209	Contraparte COOPDESARROLLO	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	2026-11-20 17:53:20.448469+00	COOPDESARROLLO Coopdesarrollo, S.C. de A.P. de R.L. de C.V.	8107c2178371a75ce4fb8e2a5c3d2e70e319a043f81fbe444e4c215e43b30e83	t
218	counterparty_version	210	Contraparte CRISTOBAL COLON	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	2026-11-20 17:53:20.489788+00	CRISTOBAL COLON Caja Popular Cristóbal Colón, S.C. de R.L. de C.V.	8107c2178371a75ce4fb8e2a5c3d2e70e319a043f81fbe444e4c215e43b30e83	t
219	counterparty_version	211	Contraparte TRANSFER	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	2026-11-20 17:53:20.530776+00	TRANSFER Operadora de Pagos Móviles México, S.A. de C.V.	8107c2178371a75ce4fb8e2a5c3d2e70e319a043f81fbe444e4c215e43b30e83	t
220	counterparty_version	212	Contraparte PROFUTURO	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	2026-11-20 17:53:20.57398+00	PROFUTURO Profuturo Afore, S.A. de C.V.	8107c2178371a75ce4fb8e2a5c3d2e70e319a043f81fbe444e4c215e43b30e83	t
221	counterparty_version	213	Contraparte FONDO (FIRA)	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	2026-11-20 17:53:20.620387+00	FONDO (FIRA) Fondo de Garantía y Fomento para la Agricultura, Ganaderia y Avicultura	8107c2178371a75ce4fb8e2a5c3d2e70e319a043f81fbe444e4c215e43b30e83	t
222	counterparty_version	214	Contraparte INDEVAL	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	2026-11-20 17:53:20.669112+00	INDEVAL S.D. Indeval, S.A. de C.V. Institución para el Depósito de Valores	8107c2178371a75ce4fb8e2a5c3d2e70e319a043f81fbe444e4c215e43b30e83	t
223	counterparty_version	215	Contraparte UALÁ	https://www.banxico.org.mx/sistemas-de-pago/codi-avances-banco-mexico.html	2026-11-20 17:53:36.54412+00	UALÁ	9e0466e68b182e6cea0ef6ac3949cffe9ca82e7928d788fb1db960fe5c4416fc	t
224	counterparty_version	216	Contraparte ALBO	https://www.banxico.org.mx/sistemas-de-pago/codi-avances-banco-mexico.html	2026-11-20 17:53:36.671117+00	ALBO	9e0466e68b182e6cea0ef6ac3949cffe9ca82e7928d788fb1db960fe5c4416fc	t
225	counterparty_version	217	Contraparte BABIEN	https://www.banxico.org.mx/sistemas-de-pago/codi-avances-banco-mexico.html	2026-11-20 17:53:36.815624+00	BABIEN	9e0466e68b182e6cea0ef6ac3949cffe9ca82e7928d788fb1db960fe5c4416fc	t
226	counterparty_version	218	Contraparte BBVA MÉXICO	https://www.banxico.org.mx/sistemas-de-pago/codi-avances-banco-mexico.html	2026-11-20 17:53:37.105008+00	BBVA MÉXICO	9e0466e68b182e6cea0ef6ac3949cffe9ca82e7928d788fb1db960fe5c4416fc	t
227	counterparty_version	219	Contraparte INTERCAM	https://www.banxico.org.mx/sistemas-de-pago/codi-avances-banco-mexico.html	2026-11-20 17:53:37.391766+00	INTERCAM	9e0466e68b182e6cea0ef6ac3949cffe9ca82e7928d788fb1db960fe5c4416fc	t
228	counterparty_version	220	Contraparte VE POR MÁS	https://www.banxico.org.mx/sistemas-de-pago/codi-avances-banco-mexico.html	2026-11-20 17:53:37.653134+00	VE POR MÁS	9e0466e68b182e6cea0ef6ac3949cffe9ca82e7928d788fb1db960fe5c4416fc	t
229	counterparty_version	221	Contraparte STP	https://www.banxico.org.mx/sistemas-de-pago/codi-avances-banco-mexico.html	2026-11-20 17:53:37.756568+00	STP	9e0466e68b182e6cea0ef6ac3949cffe9ca82e7928d788fb1db960fe5c4416fc	t
230	counterparty_version	222	Contraparte Banco Bilbao Vizcaya Argentaria	https://docs.dlocal.com/docs/uruguay-payouts-v3	2026-11-20 17:54:44.646592+00	Banco Bilbao Vizcaya Argentaria	cc19044866e4d43c04bc47611f0fb751dd06ae9a31508df9c0013912dafb8d09	t
231	counterparty_version	223	Contraparte Banco de la Nación Argentina	https://docs.dlocal.com/docs/uruguay-payouts-v3	2026-11-20 17:54:44.73716+00	Banco de la Nación Argentina	cc19044866e4d43c04bc47611f0fb751dd06ae9a31508df9c0013912dafb8d09	t
232	counterparty_version	224	Contraparte Itaú	https://docs.dlocal.com/docs/uruguay-payouts-v3	2026-11-20 17:54:44.867671+00	Banco ITAU	cc19044866e4d43c04bc47611f0fb751dd06ae9a31508df9c0013912dafb8d09	t
233	counterparty_version	225	Contraparte Banco Santander	https://docs.dlocal.com/docs/uruguay-payouts-v3	2026-11-20 17:54:44.954969+00	Banco Santander	cc19044866e4d43c04bc47611f0fb751dd06ae9a31508df9c0013912dafb8d09	t
234	counterparty_version	226	Contraparte Banque Heritage	https://docs.dlocal.com/docs/uruguay-payouts-v3	2026-11-20 17:54:45.046793+00	Banque Heritage	cc19044866e4d43c04bc47611f0fb751dd06ae9a31508df9c0013912dafb8d09	t
235	counterparty_version	227	Contraparte Bapro	https://docs.dlocal.com/docs/uruguay-payouts-v3	2026-11-20 17:54:45.137369+00	Bapro	cc19044866e4d43c04bc47611f0fb751dd06ae9a31508df9c0013912dafb8d09	t
236	counterparty_version	228	Contraparte Banco de la República Oriental del Uruguay (BROU)	https://docs.dlocal.com/docs/uruguay-payouts-v3	2026-11-20 17:54:45.22627+00	BROU - Banco de la República Oriental del Uruguay	cc19044866e4d43c04bc47611f0fb751dd06ae9a31508df9c0013912dafb8d09	t
237	counterparty_version	229	Contraparte Citibank N.A. Sucursal	https://docs.dlocal.com/docs/uruguay-payouts-v3	2026-11-20 17:54:45.55255+00	Citibank N.A. Sucursal	cc19044866e4d43c04bc47611f0fb751dd06ae9a31508df9c0013912dafb8d09	t
238	counterparty_version	230	Contraparte Mi Dinero	https://docs.dlocal.com/docs/uruguay-payouts-v3	2026-11-20 17:54:45.737755+00	Mi Dinero	cc19044866e4d43c04bc47611f0fb751dd06ae9a31508df9c0013912dafb8d09	t
239	counterparty_version	231	Contraparte OCA Blue	https://docs.dlocal.com/docs/uruguay-payouts-v3	2026-11-20 17:54:45.811123+00	Oca Blue	cc19044866e4d43c04bc47611f0fb751dd06ae9a31508df9c0013912dafb8d09	t
240	counterparty_version	232	Contraparte Prex	https://docs.dlocal.com/docs/uruguay-payouts-v3	2026-11-20 17:54:45.882212+00	Prex	cc19044866e4d43c04bc47611f0fb751dd06ae9a31508df9c0013912dafb8d09	t
241	counterparty_version	233	Contraparte Scotiabank	https://docs.dlocal.com/docs/uruguay-payouts-v3	2026-11-20 17:54:46.005036+00	Scotiabank	cc19044866e4d43c04bc47611f0fb751dd06ae9a31508df9c0013912dafb8d09	t
242	counterparty_version	234	Contraparte Banco ITAU	https://docs.dlocal.com/docs/uruguay-payouts-v3	2026-11-20 17:54:46.08+00	Banco ITAU	cc19044866e4d43c04bc47611f0fb751dd06ae9a31508df9c0013912dafb8d09	t
243	counterparty_version	235	Contraparte BROU - Banco de la República Oriental del Uruguay	https://docs.dlocal.com/docs/uruguay-payouts-v3	2026-11-20 17:54:46.21126+00	BROU - Banco de la República Oriental del Uruguay	cc19044866e4d43c04bc47611f0fb751dd06ae9a31508df9c0013912dafb8d09	t
244	counterparty_version	236	Contraparte HSBC Bank	https://docs.dlocal.com/docs/uruguay-payouts-v3	2026-11-20 17:54:46.269455+00	HSBC Bank	cc19044866e4d43c04bc47611f0fb751dd06ae9a31508df9c0013912dafb8d09	t
245	counterparty_version	237	Contraparte Mi Dinero	https://docs.dlocal.com/docs/uruguay-payouts-v3	2026-11-20 18:24:57.699721+00	Mi Dinero	cc19044866e4d43c04bc47611f0fb751dd06ae9a31508df9c0013912dafb8d09	t
246	counterparty_version	238	Contraparte OCA Blue	https://docs.dlocal.com/docs/uruguay-payouts-v3	2026-11-20 18:25:06.721855+00	Oca Blue	cc19044866e4d43c04bc47611f0fb751dd06ae9a31508df9c0013912dafb8d09	t
247	counterparty_version	239	Contraparte Prex	https://docs.dlocal.com/docs/uruguay-payouts-v3	2026-11-20 18:25:17.098986+00	Prex	cc19044866e4d43c04bc47611f0fb751dd06ae9a31508df9c0013912dafb8d09	t
248	counterparty_version	240	Contraparte MONEXCB	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	2026-11-20 18:42:00.424983+00	MONEXCB Monex Casa de Bolsa, S.A. de C.V.	8107c2178371a75ce4fb8e2a5c3d2e70e319a043f81fbe444e4c215e43b30e83	t
249	counterparty_version	241	Contraparte TRF	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	2026-11-20 18:42:11.257864+00	TRF TRF Casa de Bolsa, S.A. de C.V.	8107c2178371a75ce4fb8e2a5c3d2e70e319a043f81fbe444e4c215e43b30e83	t
250	counterparty_version	242	Contraparte TRANSFER DIRECT	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	2026-11-20 18:42:29.677426+00	TRANSFER DIRECT Transfer Directo México, S.A. de C.V.	8107c2178371a75ce4fb8e2a5c3d2e70e319a043f81fbe444e4c215e43b30e83	t
251	counterparty_version	243	Contraparte STP	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	2026-11-20 18:42:40.230766+00	STP Sistema de Transferencias y Pagos STP, S.A. de C.V., Institución de Fondos de Pago Electrónico	8107c2178371a75ce4fb8e2a5c3d2e70e319a043f81fbe444e4c215e43b30e83	t
252	counterparty_version	244	Contraparte FINTOC	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	2026-11-20 19:35:37.337354+00	FINTOC FINTOC, S.A. de C.V.	8107c2178371a75ce4fb8e2a5c3d2e70e319a043f81fbe444e4c215e43b30e83	t
\.


ALTER TABLE public.evidence ENABLE TRIGGER ALL;

--
-- Data for Name: field_mappings; Type: TABLE DATA; Schema: public; Owner: -
--

ALTER TABLE public.field_mappings DISABLE TRIGGER ALL;

COPY public.field_mappings (id, channel_version_id, source_field, target_field, transform, notes, created_at) FROM stdin;
1	3	FECHA	fecha	strip	mapping_hash:7c2e9bd2efb23cdcd273e637466609e8e94090b3a98dbcdeb3968a8d08526aff	2026-11-20 13:15:34.845154+00
2	3	NOMBRE	concepto	strip	\N	2026-11-20 13:15:34.845154+00
3	3	TOT	importe	strip,decimal_coma	\N	2026-11-20 13:15:34.845154+00
4	3	CVE_DOC	referencia	strip	\N	2026-11-20 13:15:34.845154+00
5	3	CVE_DOC	id_externo	strip	\N	2026-11-20 13:15:34.845154+00
6	3	RFC	metadata.rfc_cliente	strip	\N	2026-11-20 13:15:34.845154+00
7	3	constante:moneda	moneda	supuesto	\N	2026-11-20 13:15:34.845154+00
8	5	Fecha	fecha	strip	mapping_hash:6e5bb6e93b89712dd6952769dd64fd350a580cde266daa4574ace47ba7acce59	2026-11-20 13:15:34.930027+00
9	5	Concepto	concepto	strip	\N	2026-11-20 13:15:34.930027+00
10	5	Importe	importe	strip,decimal_coma	\N	2026-11-20 13:15:34.930027+00
11	5	Moneda	moneda	strip,upper	\N	2026-11-20 13:15:34.930027+00
12	5	Referencia	referencia	strip	\N	2026-11-20 13:15:34.930027+00
13	5	Tipo	tipo_transaccion	strip,lower	\N	2026-11-20 13:15:34.930027+00
14	5	IdMovimiento	id_externo	strip	\N	2026-11-20 13:15:34.930027+00
15	1	11:cuenta	cuenta	text;decimals=0	mapping_hash:1c758dd13f7883d2429b3bc6230277fea639c7dc3aecd4d793297200185132f6	2026-11-20 13:15:35.014641+00
16	1	11:moneda	moneda	text;decimals=0	\N	2026-11-20 13:15:35.014641+00
17	1	22:fecha	fecha	date;decimals=0;date=%Y%m%d	\N	2026-11-20 13:15:35.014641+00
18	1	22:importe	importe	amount;decimals=2	\N	2026-11-20 13:15:35.014641+00
19	1	22:signo	tipo_transaccion	sign;decimals=0	\N	2026-11-20 13:15:35.014641+00
20	1	22:id_mov	id_externo	text;decimals=0	\N	2026-11-20 13:15:35.014641+00
21	1	22:concepto	concepto	text;decimals=0	\N	2026-11-20 13:15:35.014641+00
22	1	88:texto	concepto	text;decimals=0	\N	2026-11-20 13:15:35.014641+00
23	1	33:total_movs	metadata.count	text;decimals=0	\N	2026-11-20 13:15:35.014641+00
24	1	33:total_importe	metadata.total	amount;decimals=2	\N	2026-11-20 13:15:35.014641+00
25	8	line:cuenta_debitar	cuenta	text;decimals=0	mapping_hash:47e9dc7841c83c00e236260acc903edeee04e6ac2478ddac122da83518771db7	2026-11-20 13:15:35.104255+00
26	8	line:aplicativo	metadata.aplicativo	text;decimals=0	\N	2026-11-20 13:15:35.104255+00
27	8	line:tipo_pago	metadata.tipo_pago	text;decimals=0	\N	2026-11-20 13:15:35.104255+00
28	8	line:referencia	referencia	text;decimals=0	\N	2026-11-20 13:15:35.104255+00
29	8	line:cuenta_acreditar	metadata.cuenta_acreditar	text;decimals=0	\N	2026-11-20 13:15:35.104255+00
30	8	line:moneda_codigo	moneda	currency;decimals=0	\N	2026-11-20 13:15:35.104255+00
31	8	line:monto	debe	amount;decimals=2	\N	2026-11-20 13:15:35.104255+00
32	8	line:fecha	fecha	date_ddmmmaa_en;decimals=0	\N	2026-11-20 13:15:35.104255+00
33	8	line:oficina	metadata.oficina	text;decimals=0	\N	2026-11-20 13:15:35.104255+00
34	8	constante:concepto	concepto	supuesto	\N	2026-11-20 13:15:35.104255+00
35	8	constante:tipo_transaccion	tipo_transaccion	constante	\N	2026-11-20 13:15:35.104255+00
36	8	fuente:bloque	_fuente	{"citas": ["Aplicativo 8888 Pago Sueldos", "Tipo de Pago 2 Acreditación en Cuenta", "Código Moneda URGP Pesos Uruguayos US.D Dólares", "Compuesto por 15 dígitos, de los cuales los últimos dos corresponden a los decimales", "El formato es DDMMMAA siendo el valor de mes, en caracteres en mayúsculas y en inglés."], "fecha_consulta": "2026-11-19", "fuente_id": "uy-itau-formato-upload", "nota": "Citas agregadas manualmente tras verificar el PDF, páginas 2 y 3, consultado 2026-11-20", "url": "https://www.itaulinkempresa.com.uy/ilestatic/manual/Formato_Upload_IEmpresa.pdf"}	\N	2026-11-20 13:15:35.104255+00
37	3	FECHA	fecha	strip	mapping_hash:1e7d3c74c4c606d286ec9395bc80cb27f1de0e8ce8731efc3bb39865c989f3e9	2026-11-20 15:54:24.808027+00
38	3	NOMBRE	concepto	strip	\N	2026-11-20 15:54:24.808027+00
39	3	TOT	importe	strip,decimal_coma	\N	2026-11-20 15:54:24.808027+00
40	3	CVE_DOC	referencia	strip	\N	2026-11-20 15:54:24.808027+00
41	3	CVE_DOC	id_externo	strip	\N	2026-11-20 15:54:24.808027+00
42	3	RFC	metadata.rfc_cliente	strip	\N	2026-11-20 15:54:24.808027+00
43	3	constante:moneda	moneda	{"nota": "supuesto", "valor": "MXN"}	\N	2026-11-20 15:54:24.808027+00
44	5	Fecha	fecha	strip	mapping_hash:d4037cafb0e198a67212f3b6a93a48955b003809d005cff086de0e20ee1835b5	2026-11-20 15:54:24.879648+00
45	5	Concepto	concepto	strip	\N	2026-11-20 15:54:24.879648+00
46	5	Importe	importe	strip,decimal_coma	\N	2026-11-20 15:54:24.879648+00
47	5	Moneda	moneda	strip,upper	\N	2026-11-20 15:54:24.879648+00
48	5	Referencia	referencia	strip	\N	2026-11-20 15:54:24.879648+00
49	5	Tipo	tipo_transaccion	strip,lower	\N	2026-11-20 15:54:24.879648+00
50	5	IdMovimiento	id_externo	strip	\N	2026-11-20 15:54:24.879648+00
51	1	11:cuenta	cuenta	text;decimals=0	mapping_hash:4e83cfb2f8efe3579fa866f89b4709bd2a4c029eb2fdfca5637d61a19201cc89	2026-11-20 15:54:24.942351+00
52	1	11:moneda	moneda	text;decimals=0	\N	2026-11-20 15:54:24.942351+00
53	1	22:fecha	fecha	date;decimals=0;date=%Y%m%d	\N	2026-11-20 15:54:24.942351+00
54	1	22:importe	importe	amount;decimals=2	\N	2026-11-20 15:54:24.942351+00
55	1	22:signo	tipo_transaccion	sign;decimals=0	\N	2026-11-20 15:54:24.942351+00
56	1	22:id_mov	id_externo	text;decimals=0	\N	2026-11-20 15:54:24.942351+00
57	1	22:concepto	concepto	text;decimals=0	\N	2026-11-20 15:54:24.942351+00
58	1	88:texto	concepto	text;decimals=0	\N	2026-11-20 15:54:24.942351+00
59	1	33:total_movs	metadata.count	text;decimals=0	\N	2026-11-20 15:54:24.942351+00
60	1	33:total_importe	metadata.total	amount;decimals=2	\N	2026-11-20 15:54:24.942351+00
61	8	line:cuenta_debitar	cuenta	text;decimals=0	mapping_hash:2d2d1f0a2de2773cc9018408fb4902394eb6785db7e6a522dffc24a729f81345	2026-11-20 15:54:25.005765+00
62	8	line:aplicativo	metadata.aplicativo	text;decimals=0	\N	2026-11-20 15:54:25.005765+00
63	8	line:tipo_pago	metadata.tipo_pago	text;decimals=0	\N	2026-11-20 15:54:25.005765+00
64	8	line:referencia	referencia	text;decimals=0	\N	2026-11-20 15:54:25.005765+00
65	8	line:cuenta_acreditar	metadata.cuenta_acreditar	text;decimals=0	\N	2026-11-20 15:54:25.005765+00
66	8	line:moneda_codigo	moneda	currency;decimals=0	\N	2026-11-20 15:54:25.005765+00
67	8	line:monto	debe	amount;decimals=2	\N	2026-11-20 15:54:25.005765+00
68	8	line:fecha	fecha	date_ddmmmaa_en;decimals=0	\N	2026-11-20 15:54:25.005765+00
69	8	line:oficina	metadata.oficina	text;decimals=0	\N	2026-11-20 15:54:25.005765+00
70	8	constante:concepto	concepto	{"nota": "supuesto", "valor": "Pago de sueldos"}	\N	2026-11-20 15:54:25.005765+00
71	8	constante:tipo_transaccion	tipo_transaccion	{"valor": "pago_sueldos"}	\N	2026-11-20 15:54:25.005765+00
72	8	fuente:bloque	_fuente	{"citas": ["Aplicativo 8888 Pago Sueldos", "Tipo de Pago 2 Acreditación en Cuenta", "Código Moneda URGP Pesos Uruguayos US.D Dólares", "Compuesto por 15 dígitos, de los cuales los últimos dos corresponden a los decimales", "El formato es DDMMMAA siendo el valor de mes, en caracteres en mayúsculas y en inglés."], "fecha_consulta": "2026-11-19", "fuente_id": "uy-itau-formato-upload", "nota": "Citas agregadas manualmente tras verificar el PDF, páginas 2 y 3, consultado 2026-11-20", "url": "https://www.itaulinkempresa.com.uy/ilestatic/manual/Formato_Upload_IEmpresa.pdf"}	\N	2026-11-20 15:54:25.005765+00
73	3	FECHA	fecha	strip	mapping_hash:c3c2e6fb2673e2947c7a51bc1553d2bf7628a7802a4bc89a84a7bcbd6584a1ce	2026-11-20 16:45:22.250215+00
74	3	NOMBRE	concepto	strip	\N	2026-11-20 16:45:22.250215+00
75	3	TOT	importe	strip,decimal_coma	\N	2026-11-20 16:45:22.250215+00
76	3	CVE_DOC	referencia	strip	\N	2026-11-20 16:45:22.250215+00
77	3	CVE_DOC	id_externo	strip	\N	2026-11-20 16:45:22.250215+00
78	3	RFC	metadata.rfc_cliente	strip	\N	2026-11-20 16:45:22.250215+00
79	3	constante:moneda	moneda	{"nota": "supuesto", "valor": "MXN"}	\N	2026-11-20 16:45:22.250215+00
80	3	meta:ilustrativo	_meta_ilustrativo	{"ilustrativo": true}	\N	2026-11-20 16:45:22.250215+00
81	5	Fecha	fecha	strip	mapping_hash:16d9a70ada7101cbcb47bb34c8bf0304eefbc8de039d91df4d8a0529a4de6f13	2026-11-20 16:45:22.330707+00
82	5	Concepto	concepto	strip	\N	2026-11-20 16:45:22.330707+00
83	5	Importe	importe	strip,decimal_coma	\N	2026-11-20 16:45:22.330707+00
84	5	Moneda	moneda	strip,upper	\N	2026-11-20 16:45:22.330707+00
85	5	Referencia	referencia	strip	\N	2026-11-20 16:45:22.330707+00
86	5	Tipo	tipo_transaccion	strip,lower	\N	2026-11-20 16:45:22.330707+00
87	5	IdMovimiento	id_externo	strip	\N	2026-11-20 16:45:22.330707+00
88	5	meta:ilustrativo	_meta_ilustrativo	{"ilustrativo": true}	\N	2026-11-20 16:45:22.330707+00
89	1	11:cuenta	cuenta	text;decimals=0	mapping_hash:609aac6053cbb689e0f7bc582d7a27921607d4dba2741153755e1c3a55f339c1	2026-11-20 16:45:22.407258+00
90	1	11:moneda	moneda	text;decimals=0	\N	2026-11-20 16:45:22.407258+00
91	1	22:fecha	fecha	date;decimals=0;date=%Y%m%d	\N	2026-11-20 16:45:22.407258+00
92	1	22:importe	importe	amount;decimals=2	\N	2026-11-20 16:45:22.407258+00
93	1	22:signo	tipo_transaccion	sign;decimals=0	\N	2026-11-20 16:45:22.407258+00
94	1	22:id_mov	id_externo	text;decimals=0	\N	2026-11-20 16:45:22.407258+00
95	1	22:concepto	concepto	text;decimals=0	\N	2026-11-20 16:45:22.407258+00
96	1	88:texto	concepto	text;decimals=0	\N	2026-11-20 16:45:22.407258+00
97	1	33:total_movs	metadata.count	text;decimals=0	\N	2026-11-20 16:45:22.407258+00
98	1	33:total_importe	metadata.total	amount;decimals=2	\N	2026-11-20 16:45:22.407258+00
99	1	meta:ilustrativo	_meta_ilustrativo	{"ilustrativo": true}	\N	2026-11-20 16:45:22.407258+00
100	8	line:cuenta_debitar	cuenta	text;decimals=0	mapping_hash:d637138e1b6f8f62814f60bda0159e70135223168241aa432217740f9da961de	2026-11-20 16:45:22.485297+00
101	8	line:aplicativo	metadata.aplicativo	text;decimals=0	\N	2026-11-20 16:45:22.485297+00
102	8	line:tipo_pago	metadata.tipo_pago	text;decimals=0	\N	2026-11-20 16:45:22.485297+00
103	8	line:referencia	referencia	text;decimals=0	\N	2026-11-20 16:45:22.485297+00
104	8	line:cuenta_acreditar	metadata.cuenta_acreditar	text;decimals=0	\N	2026-11-20 16:45:22.485297+00
105	8	line:moneda_codigo	moneda	currency;decimals=0	\N	2026-11-20 16:45:22.485297+00
106	8	line:monto	debe	amount;decimals=2	\N	2026-11-20 16:45:22.485297+00
107	8	line:fecha	fecha	date_ddmmmaa_en;decimals=0	\N	2026-11-20 16:45:22.485297+00
108	8	line:oficina	metadata.oficina	text;decimals=0	\N	2026-11-20 16:45:22.485297+00
109	8	constante:concepto	concepto	{"nota": "supuesto", "valor": "Pago de sueldos"}	\N	2026-11-20 16:45:22.485297+00
110	8	constante:tipo_transaccion	tipo_transaccion	{"valor": "pago_sueldos"}	\N	2026-11-20 16:45:22.485297+00
111	8	fuente:bloque	_fuente	{"citas": ["Aplicativo 8888 Pago Sueldos", "Tipo de Pago 2 Acreditación en Cuenta", "Código Moneda URGP Pesos Uruguayos US.D Dólares", "Compuesto por 15 dígitos, de los cuales los últimos dos corresponden a los decimales", "El formato es DDMMMAA siendo el valor de mes, en caracteres en mayúsculas y en inglés."], "fecha_consulta": "2026-11-19", "fuente_id": "uy-itau-formato-upload", "nota": "Citas agregadas manualmente tras verificar el PDF, páginas 2 y 3, consultado 2026-11-20", "url": "https://www.itaulinkempresa.com.uy/ilestatic/manual/Formato_Upload_IEmpresa.pdf"}	\N	2026-11-20 16:45:22.485297+00
112	8	meta:ilustrativo	_meta_ilustrativo	{"ilustrativo": false}	\N	2026-11-20 16:45:22.485297+00
\.


ALTER TABLE public.field_mappings ENABLE TRIGGER ALL;

--
-- Data for Name: integration_guides; Type: TABLE DATA; Schema: public; Owner: -
--

ALTER TABLE public.integration_guides DISABLE TRIGGER ALL;

COPY public.integration_guides (id, channel_version_id, flow_markdown, code_python, created_at, source_id, spec_version, content_hash, slug) FROM stdin;
1	6	# Guía de integración API — `mx-fintoc-movements-v1`\n\nGenerado desde `integration_specs` (fuentes: mx-fintoc-movements-v1).\n\n## Autenticación\n\n### Credenciales\n\n**Valor:** API key en el header Authorization (apiKey, in: header). Además, el parámetro de query obligatorio link_token identifica el link de la cuenta.\n\n- **Cita:** `securitySchemes:\n  api_key:\n    type: apiKey\n    name: Authorization\n    in: header`\n- **Fuente:** https://docs.fintoc.com/api/movements-api/movements/movements-list.md\n\n## Endpoints (orden de la especificación)\n\n### 1. `GET /v1/accounts/{id}/movements`\n\n- **Cita:** `GET /v1/accounts/{id}/movements`\n- **Fuente:** https://docs.fintoc.com/api/movements-api/movements/movements-list.md\n\n**Parámetros:**\n\n| nombre | ubicación | obligatorio | tipo | descripción | cita |\n| --- | --- | --- | --- | --- | --- |\n| id | path | True | string | El `id` de la cuenta que contiene los movimientos a listar. | The `id` of the account that holds the movements to list. |\n| link_token | query | True | string | El `link_token` del link que contiene la cuenta, obtenido al intercambiar el link. | The `link_token` of the link that holds the account, obtained when |\n| since | query | False | string (date, ISO 8601) | Devuelve solo movimientos con `post_date` en o después de `since`. | If present, Fintoc returns only movements with\n            `post_date` on or after `since`. |\n| until | query | False | string (date, ISO 8601) | Devuelve solo movimientos con `post_date` en o antes de `until`. | If present, Fintoc returns only movements with\n            `post_date` on or before `until`. |\n| updated_since | query | False | string (date, ISO 8601) | Devuelve solo movimientos creados o actualizados después de `updated_since`. | If present, Fintoc returns only movements created or\n            updated after `updated_since`. |\n| per_page | query | False | string | Cantidad de movimientos por página. Por defecto 30; máximo 300. | Number of movements per page. Defaults to `30`. The maximum is\n            `300`. |\n| page | query | False | integer (int32) | Número de página a recuperar. Comienza en 1. | Page number to retrieve. Starts at `1`. |\n| confirmed_only | query | False | boolean | Si es true, devuelve solo movimientos confirmados. Por defecto true. Si es false, también incluye movimientos con status processing, reversed y manually_reversed. | Whether to return only confirmed movements. Defaults to `true`. When\n            `false`, the endpoint also returns movements with status\n            `processing`, `reversed`, and `manually_reversed`. |\n\n**Campos del objeto movimiento:**\n\n| nombre | tipo | descripción | cita |\n| --- | --- | --- | --- |\n| id | string | Identificador único del movimiento. | Unique identifier of the movement. |\n| object | string (const: movement) | Tipo de objeto. Siempre `movement`. | Type of the object. Always `movement`. |\n| amount | integer | Monto en la unidad más pequeña de la moneda; negativo para salidas. En CLP no tiene decimales. | Amount of the movement, in the smallest unit of the currency |\n| comment | string | null | Comentario que el emisor adjuntó al movimiento, tal como figura en la institución. | Comment the sender attached to the movement, as registered at the |\n| currency | string (patrón ^[A-Z]{3}$) | Código de moneda ISO 4217 de tres letras. | Three-letter ISO 4217 currency code of the movement. |\n| description | string | Descripción del movimiento, tal como figura en la institución. | Description of the movement, as registered at the institution. |\n| document_number | string | null | Número del documento asociado al movimiento (por ejemplo, número de cheque). null si no tiene documento. | Number of the document associated to the movement |\n| pending | boolean | Indica si el movimiento está pendiente de consolidación por la institución. | Whether the movement is pending consolidation by the institution. |\n| post_date | string (date-time) | Timestamp ISO 8601 de cuándo la institución consolidó el movimiento. | ISO 8601 timestamp of when the institution consolidated the |\n| recipient_account | object (transfer_account) | null | Cuenta que recibió la transferencia. Solo presente en transferencias; null en otros tipos. | Account that received the transfer. Only present for transfers; |\n| reference_id | string | null | Identificador del movimiento en la institución: el transfer_id si existe, si no el document_number. | Identifier of the movement at the institution: the `transfer_id` if |\n| sender_account | object (transfer_account) | null | Cuenta que envió la transferencia. Solo presente en transferencias; null en otros tipos. | Account that sent the transfer. Only present for transfers; `null` |\n| status | string (enum: confirmed, reversed, processing, manually_reversed) | Estado del movimiento. processing indica que Fintoc está verificando si la institución duplicó o revirtió el movimiento. | Status of the movement. `processing` means Fintoc is verifying |\n| transaction_date | string (date-time) | null | Timestamp ISO 8601 de cuándo ocurrió el movimiento, con precisión de hora. null si la institución solo informa post_date. | ISO 8601 timestamp of when the movement happened, with time |\n| transfer_id | string | null | Identificador de la transferencia en la institución. null si el movimiento no es una transferencia. | Identifier of the transfer at the institution. `null` if the |\n| type | string (enum: check, transfer, other) | Tipo de movimiento. | Type of the movement. |\n\n## Base URL\n\n### URL base\n\n**Valor:** https://api.fintoc.com\n\n- **Cita:** `servers:\n  - url: https://api.fintoc.com`\n- **Fuente:** https://docs.fintoc.com/api/movements-api/movements/movements-list.md\n\n## Paginación\n\n- **El tamaño de página por defecto de per_page es 30.**\n- **Cita:** `The default is `30`, and the maximum is `300`.`\n- **Fuente:** https://docs.fintoc.com/api/movements-api/movements/movements-list.md\n\n- **El máximo de per_page es 300.**\n- **Cita:** `Number of movements per page. Defaults to `30`. The maximum is\n            `300`.`\n- **Fuente:** https://docs.fintoc.com/api/movements-api/movements/movements-list.md\n\n- **Para obtener los movimientos restantes se usa el parámetro page cuando la cuenta tiene más movimientos que los que devuelve per_page.**\n- **Cita:** `If the account has more movements than `per_page` returns, use `page` to request the remaining pages.`\n- **Fuente:** https://docs.fintoc.com/api/movements-api/movements/movements-list.md\n\n- **La numeración de page comienza en 1.**\n- **Cita:** `Page number to retrieve. Starts at `1`.`\n- **Fuente:** https://docs.fintoc.com/api/movements-api/movements/movements-list.md\n\n- **La información de paginación viaja en los headers Link y X-Total-Count de la respuesta.**\n- **Cita:** `The `Link` and `X-Total-Count` headers carry the pagination information.`\n- **Fuente:** https://docs.fintoc.com/api/movements-api/movements/movements-list.md\n\n## Límites de uso\n\n### Rate limits\n\n**Valor:** desconocido\n\n*(Sin evidencia en la especificación — ver supuestos del cliente.)*\n\n## Manejo de errores (por código)\n\n- **400: solicitud inválida; el link_token falta o está vacío, o un filtro de fecha no es una fecha ISO 8601 válida.**\n- **Cita:** `Invalid request: the `link_token` is missing or empty, or a date\n            filter is not a valid ISO 8601 date.`\n- **Fuente:** https://docs.fintoc.com/api/movements-api/movements/movements-list.md\n\n- **401: API key inválida o ausente.**\n- **Cita:** `Invalid or missing API key.`\n- **Fuente:** https://docs.fintoc.com/api/movements-api/movements/movements-list.md\n\n- **402: la organización no puede acceder al producto de movimientos; venció la ventana de prueba o hay un pago pendiente.**\n- **Cita:** `The organization cannot access the movements product: the trial\n            window expired or a payment is pending.`\n- **Fuente:** https://docs.fintoc.com/api/movements-api/movements/movements-list.md\n\n- **403: el link_token es inválido o pertenece a un modo distinto al de la API key.**\n- **Cita:** `The `link_token` is invalid or belongs to a different mode than the\n            API key.`\n- **Fuente:** https://docs.fintoc.com/api/movements-api/movements/movements-list.md\n\n- **404: la cuenta no existe o no pertenece al link.**\n- **Cita:** `The account does not exist or does not belong to the link.`\n- **Fuente:** https://docs.fintoc.com/api/movements-api/movements/movements-list.md\n\nEl cliente lanza excepciones tipadas para los códigos documentados (incluido **400** cuando aplica).\n\n## Idempotencia\n\n### Idempotencia\n\n**Valor:** desconocido\n\n*(Sin evidencia en la especificación — ver supuestos del cliente.)*\n\n## Mapeo a las 16 columnas IntegrationMapper\n\n| Columna IntegrationMapper | Campo fuente |\n| --- | --- |\n| fecha | `transaction_date` o `post_date` |\n| concepto | `description` |\n| referencia | `reference_id` |\n| cuenta | configuración local / env |\n| tipo_transaccion | `type` |\n| debe / haber | signo de `amount` (unidad mínima → decimal) |\n| moneda | `currency` |\n| fecha_valor | `post_date` |\n| contraparte | vacío (no en fuente) |\n| numero_documento | `document_number` |\n| saldo | vacío (no en fuente) |\n| id_externo | `id` |\n| descripcion_original | `description` |\n| origen | `fintoc|api` |\n| metadata | `status`, `pending`, `transfer_id`, `comment` |\n\n## Supuestos del cliente (comportamiento implementado)\n\n1. **Autenticación:** envía la API key desde `FINTOC_SECRET_KEY` en el header `Authorization` tal cual indica la especificación (sin prefijo adicional si la fuente no lo exige).\n2. **Path:** sustituye `{id}` en el path por `FINTOC_ACCOUNT_ID`; `link_token` sale de `FINTOC_LINK_TOKEN`.\n3. **Paginación:** sigue `Link` con `rel="next"` cuando está presente; si no, incrementa `page` hasta una página vacía o con menos de `per_page` ítems. `X-Total-Count` se usa solo para verificar el total recibido.\n4. **429:** reintentos con `Retry-After` son defensivos ante rate limiting no detallado en la spec.\n5. **Montos:** MXN, USD y UYU con 2 decimales; CLP sin decimales (la fuente puede no listar todas las monedas).\n	"""Cliente generado — mx-fintoc-movements-v1. No editar a mano; usar generate_api."""\n\nfrom __future__ import annotations\n\nfrom app.integration.fintoc_client import FintocClientConfig, run_fintoc_sync\n\nCONFIG = FintocClientConfig(\n    base_url="https://api.fintoc.com",\n    movements_path="/v1/accounts/{id}/movements",\n    cuenta="fintoc-link",\n)\n\nSOURCE_ID = "mx-fintoc-movements-v1"\nSLUG = "fintoc"\n\n\ndef main() -> None:\n    result = run_fintoc_sync(CONFIG)\n    print(result)\n\n\nif __name__ == "__main__":\n    main()\n	2026-11-19 18:20:15.08307+00	mx-fintoc-movements-v1	3	90c784a8126a3f1c5115463e4113dc516d69a7f27789f689b4fea24a9f1003e1	fintoc
2	6	# Guía de integración API — `mx-fintoc-movements-v1`\n\nGenerado desde `integration_specs` (fuentes: mx-fintoc-movements-v1).\n\n## Autenticación\n\n### Credenciales\n\n**Valor:** API key en el header Authorization (apiKey, in: header). Además, el parámetro de query obligatorio link_token identifica el link de la cuenta.\n\n- **Cita:** `securitySchemes:\n  api_key:\n    type: apiKey\n    name: Authorization\n    in: header`\n- **Fuente:** https://docs.fintoc.com/api/movements-api/movements/movements-list.md\n\n## Endpoints (orden de la especificación)\n\n### 1. `GET /v1/accounts/{id}/movements`\n\n- **Cita:** `GET /v1/accounts/{id}/movements`\n- **Fuente:** https://docs.fintoc.com/api/movements-api/movements/movements-list.md\n\n**Parámetros:**\n\n| nombre | ubicación | obligatorio | tipo | descripción | cita |\n| --- | --- | --- | --- | --- | --- |\n| id | path | True | string | El `id` de la cuenta que contiene los movimientos a listar. | The `id` of the account that holds the movements to list. |\n| link_token | query | True | string | El `link_token` del link que contiene la cuenta, obtenido al intercambiar el link. | The `link_token` of the link that holds the account, obtained when |\n| since | query | False | string (date, ISO 8601) | Devuelve solo movimientos con `post_date` en o después de `since`. | If present, Fintoc returns only movements with\n            `post_date` on or after `since`. |\n| until | query | False | string (date, ISO 8601) | Devuelve solo movimientos con `post_date` en o antes de `until`. | If present, Fintoc returns only movements with\n            `post_date` on or before `until`. |\n| updated_since | query | False | string (date, ISO 8601) | Devuelve solo movimientos creados o actualizados después de `updated_since`. | If present, Fintoc returns only movements created or\n            updated after `updated_since`. |\n| per_page | query | False | string | Cantidad de movimientos por página. Por defecto 30; máximo 300. | Number of movements per page. Defaults to `30`. The maximum is\n            `300`. |\n| page | query | False | integer (int32) | Número de página a recuperar. Comienza en 1. | Page number to retrieve. Starts at `1`. |\n| confirmed_only | query | False | boolean | Si es true, devuelve solo movimientos confirmados. Por defecto true. Si es false, también incluye movimientos con status processing, reversed y manually_reversed. | Whether to return only confirmed movements. Defaults to `true`. When\n            `false`, the endpoint also returns movements with status\n            `processing`, `reversed`, and `manually_reversed`. |\n\n**Campos del objeto movimiento:**\n\n| nombre | tipo | descripción | cita |\n| --- | --- | --- | --- |\n| id | string | Identificador único del movimiento. | Unique identifier of the movement. |\n| object | string (const: movement) | Tipo de objeto. Siempre `movement`. | Type of the object. Always `movement`. |\n| amount | integer | Monto en la unidad más pequeña de la moneda; negativo para salidas. En CLP no tiene decimales. | Amount of the movement, in the smallest unit of the currency |\n| comment | string | null | Comentario que el emisor adjuntó al movimiento, tal como figura en la institución. | Comment the sender attached to the movement, as registered at the |\n| currency | string (patrón ^[A-Z]{3}$) | Código de moneda ISO 4217 de tres letras. | Three-letter ISO 4217 currency code of the movement. |\n| description | string | Descripción del movimiento, tal como figura en la institución. | Description of the movement, as registered at the institution. |\n| document_number | string | null | Número del documento asociado al movimiento (por ejemplo, número de cheque). null si no tiene documento. | Number of the document associated to the movement |\n| pending | boolean | Indica si el movimiento está pendiente de consolidación por la institución. | Whether the movement is pending consolidation by the institution. |\n| post_date | string (date-time) | Timestamp ISO 8601 de cuándo la institución consolidó el movimiento. | ISO 8601 timestamp of when the institution consolidated the |\n| recipient_account | object (transfer_account) | null | Cuenta que recibió la transferencia. Solo presente en transferencias; null en otros tipos. | Account that received the transfer. Only present for transfers; |\n| reference_id | string | null | Identificador del movimiento en la institución: el transfer_id si existe, si no el document_number. | Identifier of the movement at the institution: the `transfer_id` if |\n| sender_account | object (transfer_account) | null | Cuenta que envió la transferencia. Solo presente en transferencias; null en otros tipos. | Account that sent the transfer. Only present for transfers; `null` |\n| status | string (enum: confirmed, reversed, processing, manually_reversed) | Estado del movimiento. processing indica que Fintoc está verificando si la institución duplicó o revirtió el movimiento. | Status of the movement. `processing` means Fintoc is verifying |\n| transaction_date | string (date-time) | null | Timestamp ISO 8601 de cuándo ocurrió el movimiento, con precisión de hora. null si la institución solo informa post_date. | ISO 8601 timestamp of when the movement happened, with time |\n| transfer_id | string | null | Identificador de la transferencia en la institución. null si el movimiento no es una transferencia. | Identifier of the transfer at the institution. `null` if the |\n| type | string (enum: check, transfer, other) | Tipo de movimiento. | Type of the movement. |\n\n## Base URL\n\n### URL base\n\n**Valor:** https://api.fintoc.com\n\n- **Cita:** `servers:\n  - url: https://api.fintoc.com`\n- **Fuente:** https://docs.fintoc.com/api/movements-api/movements/movements-list.md\n\n## Paginación\n\n- **El tamaño de página por defecto de per_page es 30.**\n- **Cita:** `The default is `30`, and the maximum is `300`.`\n- **Fuente:** https://docs.fintoc.com/api/movements-api/movements/movements-list.md\n\n- **El máximo de per_page es 300.**\n- **Cita:** `Number of movements per page. Defaults to `30`. The maximum is\n            `300`.`\n- **Fuente:** https://docs.fintoc.com/api/movements-api/movements/movements-list.md\n\n- **Para obtener los movimientos restantes se usa el parámetro page cuando la cuenta tiene más movimientos que los que devuelve per_page.**\n- **Cita:** `If the account has more movements than `per_page` returns, use `page` to request the remaining pages.`\n- **Fuente:** https://docs.fintoc.com/api/movements-api/movements/movements-list.md\n\n- **La numeración de page comienza en 1.**\n- **Cita:** `Page number to retrieve. Starts at `1`.`\n- **Fuente:** https://docs.fintoc.com/api/movements-api/movements/movements-list.md\n\n- **La información de paginación viaja en los headers Link y X-Total-Count de la respuesta.**\n- **Cita:** `The `Link` and `X-Total-Count` headers carry the pagination information.`\n- **Fuente:** https://docs.fintoc.com/api/movements-api/movements/movements-list.md\n\n## Límites de uso\n\n### Rate limits\n\n**Valor:** desconocido\n\n*(Sin evidencia en la especificación — ver supuestos del cliente.)*\n\n## Manejo de errores (por código)\n\n- **400: solicitud inválida; el link_token falta o está vacío, o un filtro de fecha no es una fecha ISO 8601 válida.**\n- **Cita:** `Invalid request: the `link_token` is missing or empty, or a date\n            filter is not a valid ISO 8601 date.`\n- **Fuente:** https://docs.fintoc.com/api/movements-api/movements/movements-list.md\n\n- **401: API key inválida o ausente.**\n- **Cita:** `Invalid or missing API key.`\n- **Fuente:** https://docs.fintoc.com/api/movements-api/movements/movements-list.md\n\n- **402: la organización no puede acceder al producto de movimientos; venció la ventana de prueba o hay un pago pendiente.**\n- **Cita:** `The organization cannot access the movements product: the trial\n            window expired or a payment is pending.`\n- **Fuente:** https://docs.fintoc.com/api/movements-api/movements/movements-list.md\n\n- **403: el link_token es inválido o pertenece a un modo distinto al de la API key.**\n- **Cita:** `The `link_token` is invalid or belongs to a different mode than the\n            API key.`\n- **Fuente:** https://docs.fintoc.com/api/movements-api/movements/movements-list.md\n\n- **404: la cuenta no existe o no pertenece al link.**\n- **Cita:** `The account does not exist or does not belong to the link.`\n- **Fuente:** https://docs.fintoc.com/api/movements-api/movements/movements-list.md\n\nEl cliente lanza excepciones tipadas para los códigos documentados (incluido **400** cuando aplica).\n\n## Idempotencia\n\n### Idempotencia\n\n**Valor:** desconocido\n\n*(Sin evidencia en la especificación — ver supuestos del cliente.)*\n\n## Mapeo a las 16 columnas IntegrationMapper\n\n| Columna IntegrationMapper | Campo fuente |\n| --- | --- |\n| fecha | `transaction_date` o `post_date` |\n| concepto | `description` |\n| referencia | `reference_id` |\n| cuenta | configuración local / env |\n| tipo_transaccion | `type` |\n| debe / haber | signo de `amount` (unidad mínima → decimal) |\n| moneda | `currency` |\n| fecha_valor | `post_date` |\n| contraparte | vacío (no en fuente) |\n| numero_documento | `document_number` |\n| saldo | vacío (no en fuente) |\n| id_externo | `id` |\n| descripcion_original | `description` |\n| origen | `fintoc|api` |\n| metadata | `status`, `pending`, `transfer_id`, `comment` |\n\n## Supuestos del cliente (comportamiento implementado)\n\n1. **Autenticación:** envía la API key desde `FINTOC_SECRET_KEY` en el header `Authorization` tal cual indica la especificación (sin prefijo adicional si la fuente no lo exige).\n2. **Path:** sustituye `{id}` en el path por `FINTOC_ACCOUNT_ID`; `link_token` sale de `FINTOC_LINK_TOKEN`.\n3. **Paginación:** sigue `Link` con `rel="next"` cuando está presente; si no, incrementa `page` hasta una página vacía o con menos de `per_page` ítems. `X-Total-Count` se usa solo para verificar el total recibido.\n4. **429:** reintentos con `Retry-After` son defensivos ante rate limiting no detallado en la spec.\n5. **Montos:** MXN, USD y UYU con 2 decimales; CLP sin decimales (la fuente puede no listar todas las monedas).\n	#!/usr/bin/env python3\n"""Cliente generado — mx-fintoc-movements-v1. Autocontenido; no editar a mano; usar generate_api."""\n\nfrom __future__ import annotations\n\nimport hashlib\nimport json\nimport logging\nimport os\nimport re\nimport time\nfrom dataclasses import dataclass\nfrom datetime import date\nfrom decimal import Decimal\nfrom typing import Any, Iterator\nfrom urllib.parse import urljoin\n\nimport httpx\n\nlogger = logging.getLogger(__name__)\nlogging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")\n\nSOURCE_ID = "mx-fintoc-movements-v1"\nSLUG = "fintoc"\nBASE_URL = "https://api.fintoc.com"\nMOVEMENTS_PATH = "/v1/accounts/{id}/movements"\nCUENTA = "fintoc-link"\nDEFAULT_PER_PAGE = 300\n\n\nclass FintocBadRequestError(Exception):\n    """HTTP 400."""\n\n\nclass FintocAuthError(Exception):\n    """HTTP 401."""\n\n\nclass FintocPaymentRequiredError(Exception):\n    """HTTP 402."""\n\n\nclass FintocForbiddenError(Exception):\n    """HTTP 403."""\n\n\nclass FintocNotFoundError(Exception):\n    """HTTP 404."""\n\n\n@dataclass(frozen=True)\nclass FintocClientConfig:\n    base_url: str\n    movements_path: str\n    cuenta: str\n\n\nCONFIG = FintocClientConfig(\n    base_url=BASE_URL,\n    movements_path=MOVEMENTS_PATH,\n    cuenta=CUENTA,\n)\n\n\ndef resolve_movements_path(path_template: str, account_id: str) -> str:\n    return path_template.replace("{id}", account_id)\n\n\ndef parse_link_next(link_header: str | None) -> str | None:\n    if not link_header:\n        return None\n    for segment in link_header.split(","):\n        piece = segment.strip()\n        if 'rel="next"' not in piece and "rel=next" not in piece:\n            continue\n        if piece.startswith("<"):\n            end = piece.find(">")\n            if end > 1:\n                return piece[1:end]\n        match = re.search(r"<([^>]+)>", piece)\n        if match:\n            return match.group(1)\n    return None\n\n\ndef _auth_header(secret_key: str) -> dict[str, str]:\n    return {"Authorization": secret_key}\n\n\ndef _raise_for_client_error(code: int) -> None:\n    if code == 400:\n        raise FintocBadRequestError("Solicitud inválida (400)")\n    if code == 401:\n        raise FintocAuthError("API key inválida (401)")\n    if code == 402:\n        raise FintocPaymentRequiredError("Pago requerido (402)")\n    if code == 403:\n        raise FintocForbiddenError("Acceso denegado (403)")\n    if code == 404:\n        raise FintocNotFoundError("Recurso no encontrado (404)")\n\n\ndef _request_with_retries(\n    client: httpx.Client,\n    method: str,\n    url: str,\n    *,\n    headers: dict[str, str],\n    params: dict[str, Any] | None,\n    max_attempts: int = 5,\n) -> httpx.Response:\n    delay = 1.0\n    for attempt in range(max_attempts):\n        response = client.request(method, url, headers=headers, params=params, timeout=60.0)\n        if response.status_code in (400, 401, 402, 403, 404):\n            _raise_for_client_error(response.status_code)\n        if response.status_code == 429:\n            retry_after = response.headers.get("Retry-After")\n            wait = float(retry_after) if retry_after and retry_after.isdigit() else delay\n            logger.warning("429 rate limit; reintento en %ss (intento %s)", wait, attempt)\n            time.sleep(wait)\n            delay = min(delay * 2, 60.0)\n            continue\n        if response.status_code >= 500:\n            logger.warning("error %s; reintento", response.status_code)\n            time.sleep(delay)\n            delay = min(delay * 2, 60.0)\n            continue\n        if response.status_code >= 400:\n            _raise_for_client_error(response.status_code)\n        response.raise_for_status()\n        return response\n    msg = f"agotados reintentos contra {url}"\n    raise RuntimeError(msg)\n\n\ndef _absolute_url(base_url: str, ref: str) -> str:\n    if ref.startswith("http://") or ref.startswith("https://"):\n        return ref\n    return urljoin(base_url.rstrip("/") + "/", ref.lstrip("/"))\n\n\ndef _parse_items(payload: Any) -> list[dict[str, Any]]:\n    items = payload if isinstance(payload, list) else payload.get("data") if isinstance(payload, dict) else []\n    if not isinstance(items, list):\n        return []\n    return [item for item in items if isinstance(item, dict)]\n\n\ndef iter_movements(\n    config: FintocClientConfig,\n    *,\n    secret_key: str,\n    link_token: str,\n    account_id: str,\n    since: date,\n    until: date,\n    per_page: int = DEFAULT_PER_PAGE,\n) -> Iterator[dict[str, Any]]:\n    path = resolve_movements_path(config.movements_path, account_id)\n    base_list_url = urljoin(config.base_url.rstrip("/") + "/", path.lstrip("/"))\n    headers = _auth_header(secret_key)\n    next_url: str | None = None\n    page = 1\n    total_collected = 0\n    total_expected: int | None = None\n\n    with httpx.Client() as client:\n        while True:\n            if next_url:\n                request_url = _absolute_url(config.base_url, next_url)\n                params: dict[str, Any] | None = None\n            else:\n                request_url = base_list_url\n                params = {\n                    "link_token": link_token,\n                    "since": since.isoformat(),\n                    "until": until.isoformat(),\n                    "per_page": per_page,\n                    "page": page,\n                }\n            response = _request_with_retries(\n                client,\n                "GET",\n                request_url,\n                headers=headers,\n                params=params,\n            )\n            total_hdr = response.headers.get("X-Total-Count")\n            if total_hdr is not None and total_hdr.isdigit():\n                total_expected = int(total_hdr)\n            items = _parse_items(response.json())\n            if not items:\n                break\n            for item in items:\n                yield item\n            total_collected += len(items)\n            if total_expected is not None and total_collected > total_expected:\n                logger.warning(\n                    "X-Total-Count (%s) menor que ítems recopilados (%s)",\n                    total_expected,\n                    total_collected,\n                )\n            link_next = parse_link_next(response.headers.get("Link"))\n            if link_next:\n                next_url = link_next\n                continue\n            next_url = None\n            if len(items) < per_page:\n                break\n            if total_expected is not None and total_collected >= total_expected:\n                break\n            page += 1\n\n\ndef minor_unit_to_decimal(amount: int, currency: str) -> Decimal:\n    code = currency.strip().upper()\n    value = Decimal(int(amount))\n    if code == "CLP":\n        return value\n    if code in ("MXN", "USD", "UYU"):\n        return value / Decimal(100)\n    return value / Decimal(100)\n\n\ndef _parse_fecha_iso(value: object) -> date:\n    text = str(value).strip()\n    if "T" in text:\n        text = text.split("T", 1)[0]\n    if " " in text:\n        text = text.split(" ", 1)[0]\n    return date.fromisoformat(text)\n\n\ndef importe_a_debe_haber(monto: Decimal) -> tuple[Decimal | None, Decimal | None]:\n    abs_monto = abs(monto)\n    if abs_monto == 0:\n        return None, None\n    if monto < 0:\n        return abs_monto, None\n    return None, abs_monto\n\n\ndef stable_id_externo(\n    *,\n    fecha: date,\n    cuenta: str | None,\n    concepto: str,\n    referencia: str | None,\n    debe: Decimal | None,\n    haber: Decimal | None,\n    moneda: str,\n) -> str:\n    payload = "|".join(\n        [\n            fecha.isoformat(),\n            cuenta or "",\n            concepto,\n            referencia or "",\n            str(debe) if debe is not None else "",\n            str(haber) if haber is not None else "",\n            moneda,\n            "0",\n        ]\n    )\n    return hashlib.sha256(payload.encode("utf-8")).hexdigest()[:24]\n\n\ndef movement_to_transaction(movement: dict[str, Any], *, cuenta: str) -> dict[str, Any]:\n    amount_int = int(movement.get("amount") or 0)\n    currency = str(movement.get("currency") or "MXN").upper()[:3]\n    amount = minor_unit_to_decimal(amount_int, currency)\n    fecha_src = movement.get("transaction_date") or movement.get("post_date") or date.today().isoformat()\n    fecha = _parse_fecha_iso(fecha_src)\n    fecha_valor = _parse_fecha_iso(movement["post_date"]) if movement.get("post_date") else None\n    debe, haber = importe_a_debe_haber(amount)\n    concepto = str(movement.get("description") or "movimiento")\n    id_externo = str(movement.get("id") or "")\n    if not id_externo:\n        id_externo = stable_id_externo(\n            fecha=fecha,\n            cuenta=cuenta,\n            concepto=concepto,\n            referencia=str(movement.get("reference_id") or ""),\n            debe=debe,\n            haber=haber,\n            moneda=currency,\n        )\n    metadata = {\n        key: movement.get(key)\n        for key in ("status", "pending", "transfer_id", "comment")\n        if movement.get(key) is not None\n    }\n\n    def _dec(v: Decimal | None) -> float | None:\n        return float(v) if v is not None else None\n\n    return {\n        "fecha": fecha.isoformat(),\n        "concepto": concepto,\n        "referencia": movement.get("reference_id"),\n        "cuenta": cuenta,\n        "tipo_transaccion": movement.get("type"),\n        "debe": _dec(debe),\n        "haber": _dec(haber),\n        "moneda": currency,\n        "fecha_valor": fecha_valor.isoformat() if fecha_valor else None,\n        "contraparte": None,\n        "numero_documento": movement.get("document_number"),\n        "saldo": None,\n        "id_externo": id_externo,\n        "descripcion_original": concepto,\n        "origen": "fintoc|api",\n        "metadata": metadata,\n    }\n\n\ndef deduplicate_transactions(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:\n    seen: set[str] = set()\n    kept: list[dict[str, Any]] = []\n    for row in rows:\n        ext_id = str(row["id_externo"])\n        if ext_id in seen:\n            continue\n        seen.add(ext_id)\n        kept.append(row)\n    return kept\n\n\ndef movements_to_transactions(movements: list[dict[str, Any]], *, cuenta: str) -> list[dict[str, Any]]:\n    rows = [movement_to_transaction(m, cuenta=cuenta) for m in movements]\n    return deduplicate_transactions(rows)\n\n\ndef post_transactions(transactions: list[dict[str, Any]], *, target_base_url: str) -> dict[str, Any]:\n    url = target_base_url.rstrip("/") + "/api/transacciones"\n    with httpx.Client() as client:\n        response = client.post(url, json=transactions, timeout=120.0)\n        response.raise_for_status()\n        return response.json()\n\n\ndef run_fintoc_sync(config: FintocClientConfig) -> dict[str, Any]:\n    secret = os.environ["FINTOC_SECRET_KEY"]\n    link_token = os.environ["FINTOC_LINK_TOKEN"]\n    account_id = os.environ["FINTOC_ACCOUNT_ID"]\n    target_api_url = os.environ.get("TARGET_API_URL", "http://localhost:8000")\n    since = date.fromisoformat(os.environ.get("FINTOC_SINCE", "2025-01-01"))\n    until = date.fromisoformat(os.environ.get("FINTOC_UNTIL", date.today().isoformat()))\n    movements = list(\n        iter_movements(\n            config,\n            secret_key=secret,\n            link_token=link_token,\n            account_id=account_id,\n            since=since,\n            until=until,\n        )\n    )\n    transactions = movements_to_transactions(movements, cuenta=config.cuenta)\n    if not transactions:\n        return {"aceptados": 0, "rechazados": [], "ignorados": 0}\n    return post_transactions(transactions, target_base_url=target_api_url)\n\n\ndef main() -> None:\n    result = run_fintoc_sync(CONFIG)\n    print(json.dumps(result, ensure_ascii=False))\n\n\nif __name__ == "__main__":\n    main()	2026-11-20 21:39:00.582729+00	mx-fintoc-movements-v1	3	584eda116d95edeb1b715b36ada750d473d743fe7e8665c6343bbafc4d6dd2a6	fintoc
\.


ALTER TABLE public.integration_guides ENABLE TRIGGER ALL;

--
-- Data for Name: integration_specs; Type: TABLE DATA; Schema: public; Owner: -
--

ALTER TABLE public.integration_specs DISABLE TRIGGER ALL;

COPY public.integration_specs (id, source_id, source_url, version, content_hash, spec, verified_at) FROM stdin;
2	mx-fintoc-movements-v1	https://docs.fintoc.com/api/movements-api/movements/movements-list.md	1	4efd6de0f46d85843a6a3f758e14bc06a2f4a5ce388d81c3c134cf6a72a982fb	{"endpoints": [{"path": "/v1/accounts/{id}/movements", "quote": "GET /v1/accounts/{id}/movements", "method": "GET", "source_url": "https://docs.fintoc.com/api/movements-api/movements/movements-list.md"}], "pagination": {"quote": "The default is `30`, and the maximum is `300`.", "value": "Parámetros `per_page` (por defecto 30, máximo 300) y `page` (empieza en 1). La información de paginación viene en los headers `Link` y `X-Total-Count`.", "source_url": "https://docs.fintoc.com/api/movements-api/movements/movements-list.md"}, "source_ids": ["mx-fintoc-movements-v1"], "idempotency": {"quote": null, "value": "desconocido", "source_url": null}, "rate_limits": {"quote": null, "value": "desconocido", "source_url": null}, "source_urls": ["https://docs.fintoc.com/api/movements-api/movements/movements-list.md"], "extracted_at": "2026-11-19T15:57:18.827299Z", "authentication": {"quote": "using the link's `link_token` to authenticate the request", "value": "La request se autentica con el `link_token` del link, enviado como parámetro obligatorio de query (`link_token`). El esquema `api_key` se declara en el header `Authorization`.", "source_url": "https://docs.fintoc.com/api/movements-api/movements/movements-list.md"}, "error_handling": {"quote": "Details of the error that caused the request to fail.", "value": "Los errores devuelven un objeto `error` con `type`, `message` y, según el caso, `code`, `param` y `doc_url`. Códigos documentados: 400 (link_token faltante o vacío, o fecha inválida), 401 (API key inválida o ausente), 402 (producto de movimientos no accesible), 403 (link_token inválido o de otro modo), 404 (cuenta inexistente o que no pertenece al link).", "source_url": "https://docs.fintoc.com/api/movements-api/movements/movements-list.md"}}	2026-11-19 15:57:21.686545+00
4	mx-fintoc-movements-v1	https://docs.fintoc.com/api/movements-api/movements/movements-list.md	2	e172f5554910bf028c1a9a3d6470b89ee7a76b1bccdc8c35332a4bf032bc3b74	{"base_url": {"quote": "servers:\\n  - url: https://api.fintoc.com", "value": "https://api.fintoc.com", "source_url": "https://docs.fintoc.com/api/movements-api/movements/movements-list.md"}, "endpoints": [{"path": "/v1/accounts/{id}/movements", "quote": "GET /v1/accounts/{id}/movements", "method": "GET", "parametros": [{"tipo": "string", "quote": "The `id` of the account that holds the movements to list.", "nombre": "id", "ubicacion": "path", "source_url": "https://docs.fintoc.com/api/movements-api/movements/movements-list.md", "descripcion": "El id de la cuenta que contiene los movimientos a listar.", "obligatorio": "True"}, {"tipo": "string", "quote": "The `link_token` of the link that holds the account, obtained when you exchanged the link.", "nombre": "link_token", "ubicacion": "query", "source_url": "https://docs.fintoc.com/api/movements-api/movements/movements-list.md", "descripcion": "El link_token del link que contiene la cuenta, obtenido al intercambiar el link.", "obligatorio": "True"}, {"tipo": "string (format: date)", "quote": "ISO 8601 date. If present, Fintoc returns only movements with `post_date` on or after `since`.", "nombre": "since", "ubicacion": "query", "source_url": "https://docs.fintoc.com/api/movements-api/movements/movements-list.md", "descripcion": "Fecha ISO 8601. Si está presente, devuelve solo movimientos con post_date en o después de since.", "obligatorio": "False"}, {"tipo": "string (format: date)", "quote": "ISO 8601 date. If present, Fintoc returns only movements with `post_date` on or before `until`.", "nombre": "until", "ubicacion": "query", "source_url": "https://docs.fintoc.com/api/movements-api/movements/movements-list.md", "descripcion": "Fecha ISO 8601. Si está presente, devuelve solo movimientos con post_date en o antes de until.", "obligatorio": "False"}, {"tipo": "string (format: date)", "quote": "ISO 8601 date. If present, Fintoc returns only movements created or updated after `updated_since`.", "nombre": "updated_since", "ubicacion": "query", "source_url": "https://docs.fintoc.com/api/movements-api/movements/movements-list.md", "descripcion": "Fecha ISO 8601. Si está presente, devuelve solo movimientos creados o actualizados después de updated_since.", "obligatorio": "False"}, {"tipo": "string", "quote": "Number of movements per page. Defaults to `30`. The maximum is `300`.", "nombre": "per_page", "ubicacion": "query", "source_url": "https://docs.fintoc.com/api/movements-api/movements/movements-list.md", "descripcion": "Cantidad de movimientos por página. Por defecto 30. El máximo es 300.", "obligatorio": "False"}, {"tipo": "integer (int32)", "quote": "Page number to retrieve. Starts at `1`.", "nombre": "page", "ubicacion": "query", "source_url": "https://docs.fintoc.com/api/movements-api/movements/movements-list.md", "descripcion": "Número de página a recuperar. Comienza en 1.", "obligatorio": "False"}, {"tipo": "boolean", "quote": "Whether to return only confirmed movements. Defaults to `true`. When `false`, the endpoint also returns movements with status `processing`, `reversed`, and `manually_reversed`.", "nombre": "confirmed_only", "ubicacion": "query", "source_url": "https://docs.fintoc.com/api/movements-api/movements/movements-list.md", "descripcion": "Indica si devolver solo movimientos confirmados. Por defecto true. Si es false, también devuelve movimientos con estado processing, reversed y manually_reversed.", "obligatorio": "False"}], "source_url": "https://docs.fintoc.com/api/movements-api/movements/movements-list.md", "campos_respuesta": [{"tipo": "string", "quote": "Unique identifier of the movement.", "nombre": "id", "source_url": "https://docs.fintoc.com/api/movements-api/movements/movements-list.md", "descripcion": "Identificador único del movimiento."}, {"tipo": "const: movement", "quote": "Type of the object. Always `movement`.", "nombre": "object", "source_url": "https://docs.fintoc.com/api/movements-api/movements/movements-list.md", "descripcion": "Tipo del objeto. Siempre es movement."}, {"tipo": "integer", "quote": "Amount of the movement, in the smallest unit of the currency (CLP has no decimals, so the amount is in pesos). Negative for outflows.", "nombre": "amount", "source_url": "https://docs.fintoc.com/api/movements-api/movements/movements-list.md", "descripcion": "Monto del movimiento en la unidad mínima de la moneda (CLP no tiene decimales, así que el monto está en pesos). Negativo para salidas."}, {"tipo": "string | null", "quote": "Comment the sender attached to the movement, as registered at the institution.", "nombre": "comment", "source_url": "https://docs.fintoc.com/api/movements-api/movements/movements-list.md", "descripcion": "Comentario que el emisor adjuntó al movimiento, tal como fue registrado en la institución."}, {"tipo": "string (patrón ^[A-Z]{3}$)", "quote": "Three-letter ISO 4217 currency code of the movement.", "nombre": "currency", "source_url": "https://docs.fintoc.com/api/movements-api/movements/movements-list.md", "descripcion": "Código de moneda ISO 4217 de tres letras del movimiento."}, {"tipo": "string", "quote": "Description of the movement, as registered at the institution.", "nombre": "description", "source_url": "https://docs.fintoc.com/api/movements-api/movements/movements-list.md", "descripcion": "Descripción del movimiento, tal como fue registrada en la institución."}, {"tipo": "string | null", "quote": "Number of the document associated to the movement (for example, the check number). `null` if the movement has no associated document.", "nombre": "document_number", "source_url": "https://docs.fintoc.com/api/movements-api/movements/movements-list.md", "descripcion": "Número del documento asociado al movimiento (por ejemplo, el número de cheque). null si el movimiento no tiene documento asociado."}, {"tipo": "boolean", "quote": "Whether the movement is pending consolidation by the institution.", "nombre": "pending", "source_url": "https://docs.fintoc.com/api/movements-api/movements/movements-list.md", "descripcion": "Indica si el movimiento está pendiente de consolidación por la institución."}, {"tipo": "string (format: date-time)", "quote": "ISO 8601 timestamp of when the institution consolidated the movement.", "nombre": "post_date", "source_url": "https://docs.fintoc.com/api/movements-api/movements/movements-list.md", "descripcion": "Timestamp ISO 8601 de cuándo la institución consolidó el movimiento."}, {"tipo": "transfer_account | null", "quote": "Account that received the transfer. Only present for transfers; `null` for every other movement type.", "nombre": "recipient_account", "source_url": "https://docs.fintoc.com/api/movements-api/movements/movements-list.md", "descripcion": "Cuenta que recibió la transferencia. Solo presente en transferencias; null para cualquier otro tipo de movimiento."}, {"tipo": "string | null", "quote": "Identifier of the movement at the institution: the `transfer_id` if present, otherwise the `document_number`.", "nombre": "reference_id", "source_url": "https://docs.fintoc.com/api/movements-api/movements/movements-list.md", "descripcion": "Identificador del movimiento en la institución: el transfer_id si está presente, si no el document_number."}, {"tipo": "transfer_account | null", "quote": "Account that sent the transfer. Only present for transfers; `null` for every other movement type.", "nombre": "sender_account", "source_url": "https://docs.fintoc.com/api/movements-api/movements/movements-list.md", "descripcion": "Cuenta que envió la transferencia. Solo presente en transferencias; null para cualquier otro tipo de movimiento."}, {"tipo": "string (enum: confirmed, reversed, processing, manually_reversed)", "quote": "Status of the movement. `processing` means Fintoc is verifying whether the institution duplicated or reversed the movement.", "nombre": "status", "source_url": "https://docs.fintoc.com/api/movements-api/movements/movements-list.md", "descripcion": "Estado del movimiento. processing significa que Fintoc está verificando si la institución duplicó o revirtió el movimiento."}, {"tipo": "string | null (format: date-time)", "quote": "ISO 8601 timestamp of when the movement happened, with time precision. `null` when the institution only reports the `post_date`.", "nombre": "transaction_date", "source_url": "https://docs.fintoc.com/api/movements-api/movements/movements-list.md", "descripcion": "Timestamp ISO 8601 de cuándo ocurrió el movimiento, con precisión de hora. null cuando la institución solo informa el post_date."}, {"tipo": "string | null", "quote": "Identifier of the transfer at the institution. `null` if the movement is not a transfer.", "nombre": "transfer_id", "source_url": "https://docs.fintoc.com/api/movements-api/movements/movements-list.md", "descripcion": "Identificador de la transferencia en la institución. null si el movimiento no es una transferencia."}, {"tipo": "string (enum: check, transfer, other)", "quote": "Type of the movement.", "nombre": "type", "source_url": "https://docs.fintoc.com/api/movements-api/movements/movements-list.md", "descripcion": "Tipo del movimiento."}]}], "pagination": {"items": [{"quote": "The default is `30`, and the maximum is `300`.", "value": "Por defecto se devuelven 30 movimientos por página (per_page).", "source_url": "https://docs.fintoc.com/api/movements-api/movements/movements-list.md"}, {"quote": "The maximum is `300`.", "value": "El máximo de movimientos por página (per_page) es 300.", "source_url": "https://docs.fintoc.com/api/movements-api/movements/movements-list.md"}, {"quote": "If the account has more movements than `per_page` returns, use `page` to request the remaining pages.", "value": "Si la cuenta tiene más movimientos que los que devuelve per_page, se usa el parámetro page para pedir las páginas restantes.", "source_url": "https://docs.fintoc.com/api/movements-api/movements/movements-list.md"}, {"quote": "Page number to retrieve. Starts at `1`.", "value": "El parámetro page indica el número de página a recuperar y comienza en 1.", "source_url": "https://docs.fintoc.com/api/movements-api/movements/movements-list.md"}, {"quote": "The `Link` and `X-Total-Count` headers carry the pagination information.", "value": "La información de paginación viaja en los headers Link y X-Total-Count de la respuesta.", "source_url": "https://docs.fintoc.com/api/movements-api/movements/movements-list.md"}]}, "source_ids": ["mx-fintoc-movements-v1"], "idempotency": {"quote": null, "value": "desconocido", "source_url": null}, "rate_limits": {"quote": null, "value": "desconocido", "source_url": null}, "source_urls": ["https://docs.fintoc.com/api/movements-api/movements/movements-list.md"], "extracted_at": "2026-11-19T16:11:43.711553Z", "authentication": {"quote": "securitySchemes:\\n  api_key:\\n    type: apiKey\\n    name: Authorization\\n    in: header", "value": "API key enviada en el header Authorization (esquema api_key de tipo apiKey en header). Además, el endpoint exige el parámetro de query link_token.", "source_url": "https://docs.fintoc.com/api/movements-api/movements/movements-list.md"}, "error_handling": {"items": [{"quote": "Details of the error that caused the request to fail.", "value": "Los errores devuelven un objeto con la clave 'error' que incluye type, message y, opcionalmente, code, param y doc_url.", "source_url": "https://docs.fintoc.com/api/movements-api/movements/movements-list.md"}, {"quote": "Invalid request: the `link_token` is missing or empty, or a date filter is not a valid ISO 8601 date.", "value": "400: request inválido; el link_token falta o está vacío, o un filtro de fecha no es una fecha ISO 8601 válida.", "source_url": "https://docs.fintoc.com/api/movements-api/movements/movements-list.md"}, {"quote": "Invalid or missing API key.", "value": "401: API key inválida o ausente.", "source_url": "https://docs.fintoc.com/api/movements-api/movements/movements-list.md"}, {"quote": "The organization cannot access the movements product: the trial window expired or a payment is pending.", "value": "402: la organización no puede acceder al producto de movimientos; la ventana de prueba expiró o hay un pago pendiente.", "source_url": "https://docs.fintoc.com/api/movements-api/movements/movements-list.md"}, {"quote": "The `link_token` is invalid or belongs to a different mode than the API key.", "value": "403: el link_token es inválido o pertenece a un modo distinto al de la API key.", "source_url": "https://docs.fintoc.com/api/movements-api/movements/movements-list.md"}, {"quote": "The account does not exist or does not belong to the link.", "value": "404: la cuenta no existe o no pertenece al link.", "source_url": "https://docs.fintoc.com/api/movements-api/movements/movements-list.md"}]}}	2026-11-19 16:11:43.84052+00
5	mx-fintoc-movements-v1	https://docs.fintoc.com/api/movements-api/movements/movements-list.md	3	e68a395ee7e9527864d6be5eaa9651e7bb49b3e82df7fef86605701e7343f054	{"base_url": {"quote": "servers:\\n  - url: https://api.fintoc.com", "value": "https://api.fintoc.com", "source_url": "https://docs.fintoc.com/api/movements-api/movements/movements-list.md"}, "endpoints": [{"path": "/v1/accounts/{id}/movements", "quote": "GET /v1/accounts/{id}/movements", "method": "GET", "parametros": [{"tipo": "string", "quote": "The `id` of the account that holds the movements to list.", "nombre": "id", "ubicacion": "path", "source_url": "https://docs.fintoc.com/api/movements-api/movements/movements-list.md", "descripcion": "El `id` de la cuenta que contiene los movimientos a listar.", "obligatorio": "True"}, {"tipo": "string", "quote": "The `link_token` of the link that holds the account, obtained when", "nombre": "link_token", "ubicacion": "query", "source_url": "https://docs.fintoc.com/api/movements-api/movements/movements-list.md", "descripcion": "El `link_token` del link que contiene la cuenta, obtenido al intercambiar el link.", "obligatorio": "True"}, {"tipo": "string (date, ISO 8601)", "quote": "If present, Fintoc returns only movements with\\n            `post_date` on or after `since`.", "nombre": "since", "ubicacion": "query", "source_url": "https://docs.fintoc.com/api/movements-api/movements/movements-list.md", "descripcion": "Devuelve solo movimientos con `post_date` en o después de `since`.", "obligatorio": "False"}, {"tipo": "string (date, ISO 8601)", "quote": "If present, Fintoc returns only movements with\\n            `post_date` on or before `until`.", "nombre": "until", "ubicacion": "query", "source_url": "https://docs.fintoc.com/api/movements-api/movements/movements-list.md", "descripcion": "Devuelve solo movimientos con `post_date` en o antes de `until`.", "obligatorio": "False"}, {"tipo": "string (date, ISO 8601)", "quote": "If present, Fintoc returns only movements created or\\n            updated after `updated_since`.", "nombre": "updated_since", "ubicacion": "query", "source_url": "https://docs.fintoc.com/api/movements-api/movements/movements-list.md", "descripcion": "Devuelve solo movimientos creados o actualizados después de `updated_since`.", "obligatorio": "False"}, {"tipo": "string", "quote": "Number of movements per page. Defaults to `30`. The maximum is\\n            `300`.", "nombre": "per_page", "ubicacion": "query", "source_url": "https://docs.fintoc.com/api/movements-api/movements/movements-list.md", "descripcion": "Cantidad de movimientos por página. Por defecto 30; máximo 300.", "obligatorio": "False"}, {"tipo": "integer (int32)", "quote": "Page number to retrieve. Starts at `1`.", "nombre": "page", "ubicacion": "query", "source_url": "https://docs.fintoc.com/api/movements-api/movements/movements-list.md", "descripcion": "Número de página a recuperar. Comienza en 1.", "obligatorio": "False"}, {"tipo": "boolean", "quote": "Whether to return only confirmed movements. Defaults to `true`. When\\n            `false`, the endpoint also returns movements with status\\n            `processing`, `reversed`, and `manually_reversed`.", "nombre": "confirmed_only", "ubicacion": "query", "source_url": "https://docs.fintoc.com/api/movements-api/movements/movements-list.md", "descripcion": "Si es true, devuelve solo movimientos confirmados. Por defecto true. Si es false, también incluye movimientos con status processing, reversed y manually_reversed.", "obligatorio": "False"}], "source_url": "https://docs.fintoc.com/api/movements-api/movements/movements-list.md", "campos_respuesta": [{"tipo": "string", "quote": "Unique identifier of the movement.", "nombre": "id", "source_url": "https://docs.fintoc.com/api/movements-api/movements/movements-list.md", "descripcion": "Identificador único del movimiento."}, {"tipo": "string (const: movement)", "quote": "Type of the object. Always `movement`.", "nombre": "object", "source_url": "https://docs.fintoc.com/api/movements-api/movements/movements-list.md", "descripcion": "Tipo de objeto. Siempre `movement`."}, {"tipo": "integer", "quote": "Amount of the movement, in the smallest unit of the currency", "nombre": "amount", "source_url": "https://docs.fintoc.com/api/movements-api/movements/movements-list.md", "descripcion": "Monto en la unidad más pequeña de la moneda; negativo para salidas. En CLP no tiene decimales."}, {"tipo": "string | null", "quote": "Comment the sender attached to the movement, as registered at the", "nombre": "comment", "source_url": "https://docs.fintoc.com/api/movements-api/movements/movements-list.md", "descripcion": "Comentario que el emisor adjuntó al movimiento, tal como figura en la institución."}, {"tipo": "string (patrón ^[A-Z]{3}$)", "quote": "Three-letter ISO 4217 currency code of the movement.", "nombre": "currency", "source_url": "https://docs.fintoc.com/api/movements-api/movements/movements-list.md", "descripcion": "Código de moneda ISO 4217 de tres letras."}, {"tipo": "string", "quote": "Description of the movement, as registered at the institution.", "nombre": "description", "source_url": "https://docs.fintoc.com/api/movements-api/movements/movements-list.md", "descripcion": "Descripción del movimiento, tal como figura en la institución."}, {"tipo": "string | null", "quote": "Number of the document associated to the movement", "nombre": "document_number", "source_url": "https://docs.fintoc.com/api/movements-api/movements/movements-list.md", "descripcion": "Número del documento asociado al movimiento (por ejemplo, número de cheque). null si no tiene documento."}, {"tipo": "boolean", "quote": "Whether the movement is pending consolidation by the institution.", "nombre": "pending", "source_url": "https://docs.fintoc.com/api/movements-api/movements/movements-list.md", "descripcion": "Indica si el movimiento está pendiente de consolidación por la institución."}, {"tipo": "string (date-time)", "quote": "ISO 8601 timestamp of when the institution consolidated the", "nombre": "post_date", "source_url": "https://docs.fintoc.com/api/movements-api/movements/movements-list.md", "descripcion": "Timestamp ISO 8601 de cuándo la institución consolidó el movimiento."}, {"tipo": "object (transfer_account) | null", "quote": "Account that received the transfer. Only present for transfers;", "nombre": "recipient_account", "source_url": "https://docs.fintoc.com/api/movements-api/movements/movements-list.md", "descripcion": "Cuenta que recibió la transferencia. Solo presente en transferencias; null en otros tipos."}, {"tipo": "string | null", "quote": "Identifier of the movement at the institution: the `transfer_id` if", "nombre": "reference_id", "source_url": "https://docs.fintoc.com/api/movements-api/movements/movements-list.md", "descripcion": "Identificador del movimiento en la institución: el transfer_id si existe, si no el document_number."}, {"tipo": "object (transfer_account) | null", "quote": "Account that sent the transfer. Only present for transfers; `null`", "nombre": "sender_account", "source_url": "https://docs.fintoc.com/api/movements-api/movements/movements-list.md", "descripcion": "Cuenta que envió la transferencia. Solo presente en transferencias; null en otros tipos."}, {"tipo": "string (enum: confirmed, reversed, processing, manually_reversed)", "quote": "Status of the movement. `processing` means Fintoc is verifying", "nombre": "status", "source_url": "https://docs.fintoc.com/api/movements-api/movements/movements-list.md", "descripcion": "Estado del movimiento. processing indica que Fintoc está verificando si la institución duplicó o revirtió el movimiento."}, {"tipo": "string (date-time) | null", "quote": "ISO 8601 timestamp of when the movement happened, with time", "nombre": "transaction_date", "source_url": "https://docs.fintoc.com/api/movements-api/movements/movements-list.md", "descripcion": "Timestamp ISO 8601 de cuándo ocurrió el movimiento, con precisión de hora. null si la institución solo informa post_date."}, {"tipo": "string | null", "quote": "Identifier of the transfer at the institution. `null` if the", "nombre": "transfer_id", "source_url": "https://docs.fintoc.com/api/movements-api/movements/movements-list.md", "descripcion": "Identificador de la transferencia en la institución. null si el movimiento no es una transferencia."}, {"tipo": "string (enum: check, transfer, other)", "quote": "Type of the movement.", "nombre": "type", "source_url": "https://docs.fintoc.com/api/movements-api/movements/movements-list.md", "descripcion": "Tipo de movimiento."}]}], "pagination": {"items": [{"quote": "The default is `30`, and the maximum is `300`.", "value": "El tamaño de página por defecto de per_page es 30.", "source_url": "https://docs.fintoc.com/api/movements-api/movements/movements-list.md"}, {"quote": "Number of movements per page. Defaults to `30`. The maximum is\\n            `300`.", "value": "El máximo de per_page es 300.", "source_url": "https://docs.fintoc.com/api/movements-api/movements/movements-list.md"}, {"quote": "If the account has more movements than `per_page` returns, use `page` to request the remaining pages.", "value": "Para obtener los movimientos restantes se usa el parámetro page cuando la cuenta tiene más movimientos que los que devuelve per_page.", "source_url": "https://docs.fintoc.com/api/movements-api/movements/movements-list.md"}, {"quote": "Page number to retrieve. Starts at `1`.", "value": "La numeración de page comienza en 1.", "source_url": "https://docs.fintoc.com/api/movements-api/movements/movements-list.md"}, {"quote": "The `Link` and `X-Total-Count` headers carry the pagination information.", "value": "La información de paginación viaja en los headers Link y X-Total-Count de la respuesta.", "source_url": "https://docs.fintoc.com/api/movements-api/movements/movements-list.md"}]}, "source_ids": ["mx-fintoc-movements-v1"], "idempotency": {"quote": null, "value": "desconocido", "source_url": null}, "rate_limits": {"quote": null, "value": "desconocido", "source_url": null}, "source_urls": ["https://docs.fintoc.com/api/movements-api/movements/movements-list.md"], "extracted_at": "2026-11-19T17:41:44.114212Z", "authentication": {"quote": "securitySchemes:\\n  api_key:\\n    type: apiKey\\n    name: Authorization\\n    in: header", "value": "API key en el header Authorization (apiKey, in: header). Además, el parámetro de query obligatorio link_token identifica el link de la cuenta.", "source_url": "https://docs.fintoc.com/api/movements-api/movements/movements-list.md"}, "error_handling": {"items": [{"quote": "Invalid request: the `link_token` is missing or empty, or a date\\n            filter is not a valid ISO 8601 date.", "value": "400: solicitud inválida; el link_token falta o está vacío, o un filtro de fecha no es una fecha ISO 8601 válida.", "source_url": "https://docs.fintoc.com/api/movements-api/movements/movements-list.md"}, {"quote": "Invalid or missing API key.", "value": "401: API key inválida o ausente.", "source_url": "https://docs.fintoc.com/api/movements-api/movements/movements-list.md"}, {"quote": "The organization cannot access the movements product: the trial\\n            window expired or a payment is pending.", "value": "402: la organización no puede acceder al producto de movimientos; venció la ventana de prueba o hay un pago pendiente.", "source_url": "https://docs.fintoc.com/api/movements-api/movements/movements-list.md"}, {"quote": "The `link_token` is invalid or belongs to a different mode than the\\n            API key.", "value": "403: el link_token es inválido o pertenece a un modo distinto al de la API key.", "source_url": "https://docs.fintoc.com/api/movements-api/movements/movements-list.md"}, {"quote": "The account does not exist or does not belong to the link.", "value": "404: la cuenta no existe o no pertenece al link.", "source_url": "https://docs.fintoc.com/api/movements-api/movements/movements-list.md"}]}}	2026-11-19 17:41:44.371487+00
\.


ALTER TABLE public.integration_specs ENABLE TRIGGER ALL;

--
-- Data for Name: scheduler_cycles; Type: TABLE DATA; Schema: public; Owner: -
--

ALTER TABLE public.scheduler_cycles DISABLE TRIGGER ALL;

COPY public.scheduler_cycles (id, started_at, finished_at, status, error, survey_skipped, survey_exit_code) FROM stdin;
1	2026-11-20 17:51:58.27049+00	2026-11-20 17:54:46.512909+00	partial	survey exit=1	f	1
2	2026-11-20 18:08:53.865114+00	2026-11-20 18:08:54.075739+00	success	\N	t	\N
\.


ALTER TABLE public.scheduler_cycles ENABLE TRIGGER ALL;

--
-- Data for Name: sources; Type: TABLE DATA; Schema: public; Owner: -
--

ALTER TABLE public.sources DISABLE TRIGGER ALL;

COPY public.sources (id, url, kind, country, notes) FROM stdin;
4	https://www.bbva.mx/empresas/banca-electronica-y-canales/host-to-host.html	evidence	MX	[mx-bbva-host-to-host] (evidence) Servicios host to host
5	https://www.citibank.com/icg/sa/latam/uruguay/cash-management/assets/docs/pagos.pdf	evidence	UY	[uy-citibank-pagos] (evidence) Entrega automática de archivos y host to host
8	https://conocimiento.blob.core.windows.net/conocimiento/2019/APPS/Componentes/CartasTecnicas/Carta_Tecnica_Componentes_501.pdf	evidence	MX	[mx-contpaqi-carta-tecnica] (evidence) ERP sobre SQL Server
9	https://www.odoo.com/documentation/19.0/developer/reference/external_api.html	evidence	MX	[mx-odoo-external-api] (evidence) API externa de Odoo 19
11	https://saeportaldeclientes.aspel.com.mx/wp-content/uploads/2023/06/S023_Abrir_bases_de_datos_Aspel_SAE_80.pdf	evidence	MX	[mx-aspel-sae-base-datos] (evidence) Guía de soporte de Aspel: abrir la base Firebird de SAE 8 con ISQL
12	https://www.aspel.com.mx/assets/aspelcom/images/productos/prod/ficha-tecnica-prod.pdf	evidence	MX	[mx-aspel-prod-ficha] (evidence) Ficha técnica de Aspel PROD: base de datos Firebird y SQL Server
13	https://developer.alegra.com/reference	evidence	MX	[mx-alegra-api] (evidence) Referencia pública de la API de Alegra, con catálogo de parámetros por país
14	https://www.gub.uy/tramites/solicitud-informacion-contable-instituciones	evidence	UY	[uy-bcu-informacion-contable] (evidence) Saldos y movimientos por correo electrónico
15	https://prometeoapi.com/llms.txt	evidence	UY	[uy-prometeo-llms] (evidence) Documentación en formato para modelos
35	https://www.banxico.org.mx/sistemas-de-pago/codi-avances-banco-mexico.html	evidence	MX	[mx-banxico-codi] (evidence) Instituciones que ofrecen CoDi.
36	https://www.banxico.org.mx/cep-scl/	evidence	MX	[mx-banxico-cep-lotes] (evidence) Servicio de consulta por lotes con archivo TXT; evidencia de un canal basado en archivos.
16	https://docs.fintoc.com/api/movements-api/movements/movements-list.md	evidence	MX	[mx-fintoc-movements-v1] (evidence) Fintoc API v1: listado de movimientos de una cuenta
20	https://www.itaulinkempresa.com.uy/ilestatic/manual/Formato_Upload_IEmpresa.pdf	evidence	UY	[uy-itau-formato-upload] (evidence) Itaú Uruguay: formatos de archivo posicional para carga automática (pagos, cobranzas)
21	https://www.brou.com.uy/documents/20182/135410/formato-proveedores.pdf/1ee4968f-e7c1-4cdd-b31f-85d17b1b5d15	evidence	UY	[uy-brou-formato-proveedores] (evidence) BROU: formato de archivo para pago a proveedores
22	https://www.contpaqi.com/publicaciones/contabilidad/evita-la-captura-manual-de-cargas-masivas-de-documentos-bancarios	evidence	MX	[mx-contpaqi-bancos-importacion] (evidence) CONTPAQi Bancos: importación de movimientos desde hoja de cálculo o TXT
23	https://iconet.com.mx/descarga-gratis-todos-los-layouts-de-los-sistemas-aspel-ahora-mismo/	evidence	MX	[mx-aspel-layouts-iconet] (evidence) Layouts de importación de Aspel SAE, COI, NOI y BANCO (distribuidor, no Aspel oficial)
3	https://www.bcu.gub.uy/Sistema-de-Pagos/Paginas/Registro-de-Instituciones.aspx	registry	UY	[uy-bcu-registro-pagos] (registry) Emisores de dinero electrónico, proveedores de pago y cobranza, adquirentes, procesadores. Verificar robots.txt.
25	https://www.bcu.gub.uy/Sistema-de-Pagos/Paginas/Registro-de-Instituciones.aspx#tab4_26	registry	UY	[hija de uy-bcu-registro-pagos]
26	https://www.bcu.gub.uy/Sistema-de-Pagos/Paginas/Registro-de-Instituciones.aspx#tab4_26_92	registry	UY	[hija de uy-bcu-registro-pagos]
10	https://www.bcu.gub.uy/Servicios-Financieros-SSF/Paginas/bancos_Instituciones_Lst.aspx	registry	UY	[hija de uy-bcu-registro-pagos]
28	https://www.bcu.gub.uy/Sistema-de-Pagos/Paginas/Registro-de-Instituciones.aspx#ctl00_PlaceHolderMain_siteMapPath1_SkipLink	registry	UY	[hija de uy-bcu-registro-pagos]
29	https://www.bcu.gub.uy/Sistema-de-Pagos/Paginas/Registro-de-Instituciones.aspx#ctl00_ctl66_g_dac6d76c_77eb_44f7_93b9_3c5340e1972e_ctl00-filtros-container	registry	UY	[hija de uy-bcu-registro-pagos]
30	https://www.gub.uy/direccion-general-impositiva/guia-ingreso-facturacion-electronica	evidence	UY	[uy-dgi-guia-facturacion] (evidence) Guía oficial. TODO encontrar la URL exacta del listado de proveedores de software de facturación habilitados.
31	https://openbankingtracker.com/country/uy	evidence	UY	[uy-openbanking-tracker] (secondary) Sitio de terceros, no oficial; usar solo como pista y marcarlo como fuente secundaria.
32	https://www.cnbv.gob.mx/Paginas/PADR%C3%93N-DE-ENTIDADES-SUPERVISADAS.aspx	registry	MX	[mx-cnbv-pes] (registry) Padrón de Entidades Supervisadas. TODO confirmar el formato (tabla, buscador o descarga).
33	https://www.banxico.org.mx/servicios/spei_-informacion-banco-mex.html	registry	MX	[mx-banxico-spei] (registry) Participantes del SPEI.
1	https://www.banxico.org.mx/servicios/d/%7BC24C7DBC-9ABF-6F41-DA38-561CEB1401B3%7D.pdf	registry	MX	[mx-banxico-spei-participantes] (registry) Listado público de participantes directos del SPEI, PDF de 6 páginas, actualizado al 23/09/2026.
37	https://www.sat.gob.mx/minisitio/Factura/proveedores_requisitos.htm	registry	MX	[mx-sat-pac-lista] (registry) Proveedores de certificación de facturas (software de facturación).
38	https://www.sat.gob.mx/cs/Satellite?blobcol=urldata&blobkey=id&blobtable=MungoBlobs&blobwhere=1461174737970&ssbinary=true	registry	MX	[hija de mx-sat-pac-lista]
39	https://www.sat.gob.mx/cs/Satellite?blobcol=urldata&blobkey=id&blobtable=MungoBlobs&blobwhere=1461174737982&ssbinary=true	registry	MX	[hija de mx-sat-pac-lista]
40	https://www.sat.gob.mx/minisitio/Factura/cancela_aceptarechaza.htm	registry	MX	[hija de mx-sat-pac-lista]
41	https://www.sat.gob.mx/minisitio/Factura/cancela_procesocancelacion.htm	registry	MX	[hija de mx-sat-pac-lista]
42	https://www.sat.gob.mx/minisitio/Factura/conciliacion_factura.htm	registry	MX	[hija de mx-sat-pac-lista]
2	https://docs.dlocal.com/docs/uruguay-payouts-v3	evidence	UY	[uy-dlocal-payouts-uruguay] (evidence) API de payouts en Uruguay
\.


ALTER TABLE public.sources ENABLE TRIGGER ALL;

--
-- Name: change_log_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.change_log_id_seq', 275, true);


--
-- Name: channel_versions_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.channel_versions_id_seq', 17, true);


--
-- Name: channels_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.channels_id_seq', 7, true);


--
-- Name: counterparties_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.counterparties_id_seq', 173, true);


--
-- Name: counterparty_aliases_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.counterparty_aliases_id_seq', 365, true);


--
-- Name: counterparty_merges_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.counterparty_merges_id_seq', 16, true);


--
-- Name: counterparty_versions_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.counterparty_versions_id_seq', 244, true);


--
-- Name: evidence_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.evidence_id_seq', 261, true);


--
-- Name: field_mappings_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.field_mappings_id_seq', 112, true);


--
-- Name: integration_guides_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.integration_guides_id_seq', 2, true);


--
-- Name: integration_specs_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.integration_specs_id_seq', 5, true);


--
-- Name: scheduler_cycles_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.scheduler_cycles_id_seq', 2, true);


--
-- Name: sources_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.sources_id_seq', 43, true);


--
-- Name: survey_runs_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.survey_runs_id_seq', 34, true);


--
-- PostgreSQL database dump complete
--

\unrestrict H6WiAG5sEHokhCYzenE2PWa5ffXTT6IRWhkgIahOf1BEejmmwRWZezxDWTufyst

