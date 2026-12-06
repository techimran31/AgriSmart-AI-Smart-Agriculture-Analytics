import plotly.express as px
import plotly.graph_objects as go


def bar_chart(df, x, y, title):

    fig = px.bar(
        df,
        x=x,
        y=y,
        title=title,
        template="plotly_white",
        color=y,
        color_continuous_scale="Greens"
    )

    fig.update_layout(
        title_x=0.02,
        height=400
    )

    return fig


def line_chart(df, x, y, title):

    fig = px.line(
        df,
        x=x,
        y=y,
        title=title,
        markers=True,
        template="plotly_white"
    )

    fig.update_layout(
        title_x=0.02,
        height=400
    )

    return fig


def pie_chart(df, names, values, title):

    fig = px.pie(
        df,
        names=names,
        values=values,
        title=title,
        hole=0.45
    )

    fig.update_layout(
        title_x=0.02,
        height=400
    )

    return fig


def correlation_chart(correlation):

    fig = go.Figure(
        data=go.Heatmap(
            z=correlation.values,
            x=correlation.columns,
            y=correlation.index,
            colorscale="RdYlGn",
            zmin=-1,
            zmax=1
        )
    )

    fig.update_layout(
        title="Feature Correlation Analysis",
        height=500
    )

    return fig