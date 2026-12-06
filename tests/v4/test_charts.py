import pytest
from v4 import charts
from v4.schemas import Status
from v4.scoring import recommend

@pytest.mark.parametrize('name',['build_heatmap_figure','build_states_figure','build_evidence_figure','build_ranking_figure','build_contributions_figure'])
def test_figures_use_snapshot(comparison,prefs,name):
    fig=getattr(charts,name)(comparison,prefs)
    assert fig is not None and fig.to_plotly_json()['data']

def test_heatmap_preserves_all_states(comparison):
    fig=charts.build_heatmap_figure(comparison)
    assert fig.data[0].z[2][1]==list(Status).index(Status.UNKNOWN)

def test_radar_not_closed_over_unknown(comparison,prefs):assert charts.build_radar_figure(comparison,prefs) is None

def test_quantitative_not_used_for_boolean(comparison):assert charts.build_quantitative_figure(comparison,criterion_id='movilidad') is None

def test_sensitivity_and_tornado(comparison,prefs):
    fig=charts.build_sensitivity_figure(comparison,prefs,'movilidad')
    assert len(fig.data)==6 and list(fig.data[0].x)==list(range(6))
    assert len(charts.build_tornado_figure(comparison,prefs,'A').data)==2

def test_pareto_no_fake_values(comparison,prefs):assert charts.build_pareto_figure(comparison,prefs,'movilidad','comodidad') is None

@pytest.mark.parametrize('name',['build_benchmark_figure','build_confusion_figure','build_retrieval_figure','build_regression_figure'])
def test_lab_without_data_has_no_invented_metric(name):assert getattr(charts,name)([]) is None

def test_regression_rejects_different_datasets():
    with pytest.raises(ValueError):charts.build_regression_figure([{'dataset_hash':'a'},{'dataset_hash':'b'}])

def test_confusion_support():
    f=charts.build_confusion_figure([{'gold':'UNKNOWN','predicted':'TECHNICAL_ERROR'}])
    assert sum(sum(row) for row in f.data[0].z)==1

def test_state_bars_common_denominator(comparison):
    fig=charts.build_states_figure(comparison)
    assert all(sum(trace.y[i] for trace in fig.data)==len(comparison.criteria) for i in range(len(comparison.products)))

def test_contribution_upper_equals_ranking(comparison,prefs):
    fig=charts.build_contributions_figure(comparison,prefs);r=recommend(comparison,prefs)
    for i,row in enumerate(r.ranking):assert sum(t.y[i] for t in fig.data)==pytest.approx(row.upper_score)


def test_status_radar_counts_unknown_separately():
    from v4.fixtures import example
    from v4.charts import build_status_radar_figure
    from v4.schemas import Status
    result=example()
    fig=build_status_radar_figure(result,['B'])
    values=list(fig.data[0].r)[:-1]
    assert sum(values)==len(result.criteria)
    assert values[list(Status).index(Status.UNKNOWN)]==1
    assert values[list(Status).index(Status.EXCLUDED)]==0
    assert fig.data[0].fill=='none'
    assert build_status_radar_figure(result,[]) is None


def test_product_colors_stay_identical_across_charts_and_selection():
    from v4.fixtures import example
    from v4.charts import build_status_radar_figure,build_evidence_figure,product_color
    result=example()
    radar=build_status_radar_figure(result,['B','C'])
    bars=build_evidence_figure(result)
    assert radar.data[0].line.color==bars.data[1].marker.color==product_color('B')
    assert radar.data[1].line.color==bars.data[2].marker.color==product_color('C')
