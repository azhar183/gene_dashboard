import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import numpy as np
from datetime import datetime

# 🎨 Page Configuration
st.set_page_config(
    page_title="🧬 Advanced Genomic Explorer",
    page_icon="🧬",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 10px;
        border-left: 5px solid #1f77b4;
    }
    .plot-container {
        background-color: white;
        padding: 1rem;
        border-radius: 10px;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
    }
</style>
""", unsafe_allow_html=True)

# 📊 Generate Enhanced Sample Data
@st.cache_data
def generate_enhanced_data():
    np.random.seed(42)
    
    genes = ['TP53', 'BRCA1', 'EGFR', 'MYC', 'AKT1', 'PTEN', 'KRAS', 'BRAF', 'PIK3CA', 'MET']
    tissues = ['Liver', 'Lung', 'Brain', 'Breast', 'Colon', 'Kidney', 'Prostate', 'Ovary', 'Pancreas', 'Skin']
    conditions = ['Normal', 'Primary Tumor', 'Metastatic', 'Recurrent']
    cancer_types = ['Breast Cancer', 'Lung Adenocarcinoma', 'Glioblastoma', 'Colorectal Cancer', 'Melanoma']
    
    data = []
    for gene in genes:
        for tissue in tissues:
            for condition in conditions:
                for cancer in cancer_types[:2]:  # Limit combinations
                    # Simulate realistic expression patterns
                    if condition == 'Normal':
                        base_expr = np.random.normal(20, 5)
                    elif condition == 'Primary Tumor':
                        base_expr = np.random.normal(45, 15)
                    elif condition == 'Metastatic':
                        base_expr = np.random.normal(60, 20)
                    else:  # Recurrent
                        base_expr = np.random.normal(55, 18)
                    
                    # Gene-specific effects
                    gene_effects = {
                        'TP53': 1.2, 'BRCA1': 0.8, 'EGFR': 1.5, 
                        'MYC': 1.7, 'KRAS': 1.3, 'BRAF': 1.4
                    }
                    gene_factor = gene_effects.get(gene, 1.0)
                    
                    # Tissue-specific effects
                    tissue_factors = {
                        'Lung': 1.3, 'Brain': 0.6, 'Liver': 1.1, 
                        'Breast': 1.4, 'Pancreas': 1.6
                    }
                    tissue_factor = tissue_factors.get(tissue, 1.0)
                    
                    expression = max(1, base_expr * gene_factor * tissue_factor + np.random.normal(0, 5))
                    
                    # Add p-values and significance
                    p_value = np.random.beta(1, 10)  # Most values are small
                    fold_change = np.random.normal(2, 0.5) if condition != 'Normal' else 1.0
                    
                    data.append({
                        'Gene': gene,
                        'Tissue': tissue,
                        'Expression': round(expression, 2),
                        'Condition': condition,
                        'Cancer_Type': cancer,
                        'P_Value': round(p_value, 4),
                        'Fold_Change': round(fold_change, 2),
                        'Significant': p_value < 0.05,
                        'Patient_ID': f"PT{np.random.randint(1000, 9999)}",
                        'Time_Point': np.random.choice(['Diagnosis', 'Treatment', 'Follow-up']),
                        'Mutation_Status': np.random.choice(['Wildtype', 'Mutated'], p=[0.7, 0.3])
                    })
    
    return pd.DataFrame(data)

# 📈 Advanced Visualization Functions
def create_volcano_plot(df, pval_threshold=0.05, fc_threshold=2):
    """Create an interactive volcano plot"""
    fig = px.scatter(
        df, 
        x='Fold_Change', 
        y=-np.log10(df['P_Value']),
        color='Significant',
        hover_data=['Gene', 'Tissue', 'Condition'],
        title='📊 Volcano Plot - Differential Expression',
        labels={'x': 'Log2 Fold Change', 'y': '-Log10(P-value)'},
        color_discrete_map={True: '#E74C3C', False: '#3498DB'}
    )
    
    # Add significance thresholds
    fig.add_hline(y=-np.log10(pval_threshold), line_dash="dash", line_color="red")
    fig.add_vline(x=fc_threshold, line_dash="dash", line_color="red")
    fig.add_vline(x=-fc_threshold, line_dash="dash", line_color="red")
    
    return fig

def create_expression_heatmap(df, selected_genes, selected_tissues):
    """Create an interactive clustered heatmap"""
    heatmap_data = df.pivot_table(
        values='Expression',
        index='Gene',
        columns='Tissue',
        aggfunc='mean'
    ).fillna(0)
    
    fig = px.imshow(
        heatmap_data,
        title='🔥 Expression Heatmap with Clustering',
        color_continuous_scale='Viridis',
        aspect='auto'
    )
    fig.update_layout(xaxis_title='Tissues', yaxis_title='Genes')
    return fig

def create_interactive_network(genes):
    """Create a protein-protein interaction network"""
    # Simplified network data
    nodes = [{'id': gene, 'group': i % 3} for i, gene in enumerate(genes)]
    
    # Create some random edges for demonstration
    edges = []
    for i, gene1 in enumerate(genes):
        for gene2 in genes[i+1:min(i+4, len(genes))]:
            if np.random.random() > 0.7:
                edges.append({'source': gene1, 'target': gene2, 'value': np.random.randint(1, 10)})
    
    # Create network graph
    fig = go.Figure()
    
    # Add edges
    for edge in edges:
        fig.add_trace(go.Scatter(
            x=[], y=[],
            line=dict(width=edge['value']*0.5, color='#888'),
            hoverinfo='none',
            mode='lines'))
    
    # Add nodes
    node_x = []
    node_y = []
    for node in nodes:
        x = np.random.rand()
        y = np.random.rand()
        node_x.append(x)
        node_y.append(y)
    
    fig.add_trace(go.Scatter(
        x=node_x, y=node_y,
        mode='markers+text',
        text=genes,
        textposition="middle center",
        marker=dict(
            size=20,
            color=[f'hsl({i*360/len(genes)},100%,50%)' for i in range(len(genes))],
            line=dict(width=2, color='white')
        )
    ))
    
    fig.update_layout(
        title='🕸️ Protein-Protein Interaction Network',
        showlegend=False,
        hovermode='closest',
        margin=dict(b=20,l=5,r=5,t=40),
        annotations=[ dict(
            text="Interactive gene network",
            showarrow=False,
            xref="paper", yref="paper",
            x=0.005, y=-0.002 ) ],
        xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
        yaxis=dict(showgrid=False, zeroline=False, showticklabels=False))
    
    return fig

def create_survival_plot():
    """Create a simulated survival analysis plot"""
    times = np.linspace(0, 60, 100)
    survival_prob = np.exp(-0.1 * times)
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=times, y=survival_prob,
        mode='lines',
        name='Overall Survival',
        line=dict(color='#E74C3C', width=3)
    ))
    
    fig.update_layout(
        title='📈 Survival Analysis',
        xaxis_title='Time (months)',
        yaxis_title='Survival Probability',
        template='plotly_white'
    )
    
    return fig

# 🎛️ Main Dashboard
def main():
    # Header
    st.markdown('<h1 class="main-header">🧬 Advanced Genomic Explorer</h1>', unsafe_allow_html=True)
    st.markdown("### Interactive Visualization Platform for Genomic Data Analysis")
    
    # Load data
    df = generate_enhanced_data()
    
    # Sidebar with advanced filters
    st.sidebar.header("🎛️ Control Panel")
    
    # Gene selection with search
    available_genes = df['Gene'].unique()
    selected_genes = st.sidebar.multiselect(
        "🔍 Select Genes:",
        options=available_genes,
        default=available_genes[:3],
        help="Choose genes to analyze"
    )
    
    # Tissue selection
    available_tissues = df['Tissue'].unique()
    selected_tissues = st.sidebar.multiselect(
        "🧬 Select Tissues:",
        options=available_tissues,
        default=available_tissues[:5]
    )
    
    # Condition selection
    available_conditions = df['Condition'].unique()
    selected_conditions = st.sidebar.multiselect(
        "🏥 Select Conditions:",
        options=available_conditions,
        default=available_conditions
    )
    
    # Advanced filters
    st.sidebar.header("⚙️ Advanced Filters")
    
    pval_threshold = st.sidebar.slider(
        "P-value Threshold:",
        min_value=0.001, max_value=0.1, value=0.05, step=0.001
    )
    
    fc_threshold = st.sidebar.slider(
        "Fold Change Threshold:",
        min_value=1.0, max_value=5.0, value=2.0, step=0.1
    )
    
    # Filter data
    filtered_df = df[
        (df['Gene'].isin(selected_genes)) &
        (df['Tissue'].isin(selected_tissues)) &
        (df['Condition'].isin(selected_conditions))
    ]
    
    # Main dashboard layout
    if filtered_df.empty:
        st.warning("⚠️ No data matches your filters. Please adjust your selection.")
        return
    
    # Key Metrics
    st.subheader("📊 Dashboard Overview")
    col1, col2, col3, col4, col5 = st.columns(5)
    
    with col1:
        st.markdown('<div class="metric-card">', unsafe_allow_html=True)
        st.metric("Total Genes", len(selected_genes))
        st.markdown('</div>', unsafe_allow_html=True)
    
    with col2:
        st.markdown('<div class="metric-card">', unsafe_allow_html=True)
        significant_genes = filtered_df[filtered_df['Significant']]['Gene'].nunique()
        st.metric("Significant Genes", significant_genes)
        st.markdown('</div>', unsafe_allow_html=True)
    
    with col3:
        st.markdown('<div class="metric-card">', unsafe_allow_html=True)
        avg_fc = filtered_df['Fold_Change'].mean()
        st.metric("Avg Fold Change", f"{avg_fc:.2f}")
        st.markdown('</div>', unsafe_allow_html=True)
    
    with col4:
        st.markdown('<div class="metric-card">', unsafe_allow_html=True)
        total_samples = len(filtered_df)
        st.metric("Total Samples", total_samples)
        st.markdown('</div>', unsafe_allow_html=True)
    
    with col5:
        st.markdown('<div class="metric-card">', unsafe_allow_html=True)
        high_expr = len(filtered_df[filtered_df['Expression'] > 50])
        st.metric("High Expression", high_expr)
        st.markdown('</div>', unsafe_allow_html=True)
    
    # Tabbed interface for different visualizations
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "📈 Expression Analysis", 
        "🔥 Heatmaps", 
        "🕸️ Networks", 
        "📊 Statistics",
        "🔍 Raw Data"
    ])
    
    with tab1:
        st.subheader("📈 Advanced Expression Analysis")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown('<div class="plot-container">', unsafe_allow_html=True)
            # Interactive bar chart with animation
            fig_animated = px.bar(
                filtered_df,
                x='Tissue',
                y='Expression',
                color='Condition',
                animation_frame='Gene',
                title='🎬 Animated Expression Across Genes',
                barmode='group',
                hover_data=['P_Value', 'Fold_Change']
            )
            st.plotly_chart(fig_animated, use_container_width=True)
            st.markdown('</div>', unsafe_allow_html=True)
        
        with col2:
            st.markdown('<div class="plot-container">', unsafe_allow_html=True)
            # 3D Scatter plot
            fig_3d = px.scatter_3d(
                filtered_df,
                x='Expression',
                y='Fold_Change',
                z='P_Value',
                color='Gene',
                symbol='Condition',
                size='Expression',
                title='🔄 3D Expression Landscape',
                hover_data=['Tissue', 'Cancer_Type']
            )
            st.plotly_chart(fig_3d, use_container_width=True)
            st.markdown('</div>', unsafe_allow_html=True)
    
    with tab2:
        st.subheader("🔥 Interactive Heatmaps")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown('<div class="plot-container">', unsafe_allow_html=True)
            # Expression heatmap
            fig_heatmap = create_expression_heatmap(filtered_df, selected_genes, selected_tissues)
            st.plotly_chart(fig_heatmap, use_container_width=True)
            st.markdown('</div>', unsafe_allow_html=True)
        
        with col2:
            st.markdown('<div class="plot-container">', unsafe_allow_html=True)
            # Correlation heatmap
            corr_data = filtered_df.pivot_table(
                values='Expression', 
                index='Gene', 
                columns='Tissue', 
                aggfunc='mean'
            ).corr()
            
            fig_corr = px.imshow(
                corr_data,
                title='🔄 Tissue-Tissue Correlation',
                color_continuous_scale='RdBu_r',
                aspect='auto'
            )
            st.plotly_chart(fig_corr, use_container_width=True)
            st.markdown('</div>', unsafe_allow_html=True)
    
    with tab3:
        st.subheader("🕸️ Network & Pathway Analysis")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown('<div class="plot-container">', unsafe_allow_html=True)
            # Network graph
            fig_network = create_interactive_network(selected_genes)
            st.plotly_chart(fig_network, use_container_width=True)
            st.markdown('</div>', unsafe_allow_html=True)
        
        with col2:
            st.markdown('<div class="plot-container">', unsafe_allow_html=True)
            # Survival plot
            fig_survival = create_survival_plot()
            st.plotly_chart(fig_survival, use_container_width=True)
            st.markdown('</div>', unsafe_allow_html=True)
    
    with tab4:
        st.subheader("📊 Statistical Analysis")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown('<div class="plot-container">', unsafe_allow_html=True)
            # Volcano plot
            fig_volcano = create_volcano_plot(filtered_df, pval_threshold, fc_threshold)
            st.plotly_chart(fig_volcano, use_container_width=True)
            st.markdown('</div>', unsafe_allow_html=True)
        
        with col2:
            st.markdown('<div class="plot-container">', unsafe_allow_html=True)
            # Violin plot
            fig_violin = px.violin(
                filtered_df,
                x='Gene',
                y='Expression',
                color='Condition',
                box=True,
                points="all",
                title='🎻 Expression Distribution by Gene',
                hover_data=['Tissue', 'P_Value']
            )
            st.plotly_chart(fig_violin, use_container_width=True)
            st.markdown('</div>', unsafe_allow_html=True)
    
    with tab5:
        st.subheader("🔍 Data Explorer")
        
        # Interactive data table
        st.dataframe(
            filtered_df,
            use_container_width=True,
            height=400
        )
        
        # Download options
        col1, col2 = st.columns(2)
        
        with col1:
            csv = filtered_df.to_csv(index=False)
            st.download_button(
                label="📥 Download Filtered CSV",
                data=csv,
                file_name=f"genomic_data_{datetime.now().strftime('%Y%m%d')}.csv",
                mime="text/csv"
            )
        
        with col2:
            # Summary statistics
            st.write("📋 **Dataset Summary:**")
            st.write(f"- Total rows: {len(filtered_df)}")
            st.write(f"- Significant findings: {len(filtered_df[filtered_df['Significant']])}")
            st.write(f"- Data range: {filtered_df['Expression'].min():.1f} - {filtered_df['Expression'].max():.1f}")
    
    # Footer
    st.markdown("---")
    st.markdown(
        "🔬 *Advanced Genomic Explorer v2.0 | Built with Streamlit & Plotly*"
    )

if __name__ == "__main__":
    main()