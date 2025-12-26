# 导入依赖库
import pandas as pd
import streamlit as st
import numpy as np
from datetime import datetime, timedelta

# Streamlit页面基础配置
st.set_page_config(
    page_title="2022商场销售数据仪表板",
    page_icon="🛒",
    layout="wide",
    initial_sidebar_state="expanded"
)

# -------------------------- 创建模拟数据 --------------------------
@st.cache_data
def create_sample_data():
    """创建模拟销售数据"""
    np.random.seed(42)
    
    # 生成日期范围
    start_date = datetime(2022, 1, 1)
    end_date = datetime(2022, 3, 31)
    dates = []
    current_date = start_date
    while current_date <= end_date:
        dates.append(current_date)
        current_date += timedelta(days=1)
    
    # 生成1000条销售记录
    n_records = 1000
    
    df = pd.DataFrame({
        '订单号': [f'ORD{i:04d}' for i in range(1, n_records+1)],
        '分店': np.random.choice(['A店', 'B店', 'C店'], n_records),
        '城市': np.random.choice(['太原', '临汾', '大同'], n_records),
        '顾客类型': np.random.choice(['会员用户', '普通用户'], n_records),
        '性别': np.random.choice(['男', '女'], n_records),
        '产品类型': np.random.choice(['食品健康', '电子配件', '时尚配饰', '家居园艺', '运动户外', '美容护理'], n_records),
        '单价': np.random.uniform(10, 200, n_records).round(2),
        '数量': np.random.randint(1, 10, n_records),
        '日期': np.random.choice(dates, n_records),
        '评分': np.random.uniform(4.0, 10.0, n_records).round(1)
    })
    
    # 计算总价
    df['总价'] = (df['单价'] * df['数量']).round(2)
    
    # 数据预处理
    df['日期'] = pd.to_datetime(df['日期'])
    df['月份'] = df['日期'].dt.month
    df['月份名称'] = df['月份'].map({1: '1月', 2: '2月', 3: '3月'})
    df['顾客类型_性别'] = df['顾客类型'] + '-' + df['性别']
    
    return df

# 加载数据
df = create_sample_data()

# -------------------------- 核心指标计算 --------------------------
# 销售类指标
total_sales = df['总价'].sum()
avg_order_sales = df['总价'].mean()
total_orders = len(df)
total_quantity = df['数量'].sum()

# 评价类指标
avg_rating = df['评分'].mean()
max_rating = df['评分'].max()
min_rating = df['评分'].min()

# 维度分析指标
top_product = df.groupby('产品类型')['总价'].sum().idxmax()
top_branch = df.groupby('分店')['总价'].sum().idxmax()
member_sales_ratio = df[df['顾客类型'] == '会员用户']['总价'].sum() / total_sales

# -------------------------- 页面布局与展示 --------------------------
# 页面标题
st.title("🛒 2022年前3个月商场销售数据综合仪表板")
st.divider()

# 第一行：核心指标卡片（4列布局）
st.subheader("核心业务指标")
col1, col2, col3, col4 = st.columns(4, gap="large")

with col1:
    st.metric(
        label="总销售额", 
        value=f"¥{total_sales:,.2f}", 
        delta=f"总订单数：{total_orders}单"
    )
    st.caption(f"会员销售占比：{member_sales_ratio:.1%}")

with col2:
    st.metric(
        label="每单平均销售额", 
        value=f"¥{avg_order_sales:.2f}", 
        delta=f"总销量：{total_quantity}件"
    )

with col3:
    st.metric(
        label="顾客平均评分", 
        value=f"{avg_rating:.1f}★", 
        delta=f"区间：{min_rating:.1f}-{max_rating:.1f}★"
    )

with col4:
    st.metric(
        label="销售额TOP1产品", 
        value=top_product, 
        delta=f"TOP1分店：{top_branch}"
    )

st.divider()

# 第二行：趋势图与占比图（2列布局）
col_left, col_right = st.columns(2, gap="large")

# 左列：各月份销售额趋势图
with col_left:
    st.subheader("各月份销售额趋势")
    monthly_sales = df.groupby('月份名称')['总价'].sum().reindex(['1月', '2月', '3月'])
    
    # 使用Streamlit内置图表
    st.line_chart(monthly_sales, height=400)
    
    # 显示数据表格
    monthly_df = pd.DataFrame({
        '月份': monthly_sales.index,
        '销售额': monthly_sales.values,
        '销售额(万元)': (monthly_sales.values / 10000).round(2)
    })
    st.dataframe(monthly_df, use_container_width=True)

# 右列：产品类型销售额占比
with col_right:
    st.subheader("各产品类型销售额占比")
    product_sales = df.groupby('产品类型')['总价'].sum().sort_values(ascending=False)
    
    # 使用Streamlit内置图表
    st.bar_chart(product_sales, height=400)
    
    # 显示数据表格
    product_df = pd.DataFrame({
        '产品类型': product_sales.index,
        '销售额': product_sales.values,
        '占比(%)': (product_sales.values / total_sales * 100).round(1)
    })
    st.dataframe(product_df, use_container_width=True)

st.divider()

# 第三行：细分维度分析（2列布局）
col1, col2 = st.columns(2, gap="large")

# 左列：各分店销售额对比
with col1:
    st.subheader("各分店销售额对比")
    branch_sales = df.groupby('分店')['总价'].sum()
    
    # 使用Streamlit内置图表
    st.bar_chart(branch_sales, height=300)
    
    # 显示数据表格
    branch_df = pd.DataFrame({
        '分店': branch_sales.index,
        '销售额': branch_sales.values,
        '占比(%)': (branch_sales.values / total_sales * 100).round(1)
    })
    st.dataframe(branch_df, use_container_width=True)

# 右列：顾客类型-性别销售额分布
with col2:
    st.subheader("顾客类型-性别销售分布")
    gender_type_sales = df.groupby('顾客类型_性别')['总价'].sum()
    
    # 使用Streamlit内置图表
    st.bar_chart(gender_type_sales, height=300)
    
    # 显示数据表格
    gender_df = pd.DataFrame({
        '客户群体': gender_type_sales.index,
        '销售额': gender_type_sales.values,
        '占比(%)': (gender_type_sales.values / total_sales * 100).round(1)
    })
    st.dataframe(gender_df, use_container_width=True)

st.divider()

# 第四行：数据明细表格
st.subheader("销售数据明细（可筛选）")

# 筛选控件
col_filter1, col_filter2, col_filter3 = st.columns(3, gap="small")

with col_filter1:
    branch_filter = st.selectbox(
        "筛选分店", 
        options=["全部"] + sorted(df['分店'].unique().tolist())
    )

with col_filter2:
    product_filter = st.selectbox(
        "筛选产品类型", 
        options=["全部"] + sorted(df['产品类型'].unique().tolist())
    )

with col_filter3:
    rating_filter = st.slider(
        "筛选评分", 
        min_value=float(df['评分'].min()), 
        max_value=float(df['评分'].max()), 
        value=(4.0, 10.0)
    )

# 应用筛选
filtered_df = df.copy()

if branch_filter != "全部":
    filtered_df = filtered_df[filtered_df['分店'] == branch_filter]

if product_filter != "全部":
    filtered_df = filtered_df[filtered_df['产品类型'] == product_filter]

filtered_df = filtered_df[
    (filtered_df['评分'] >= rating_filter[0]) & 
    (filtered_df['评分'] <= rating_filter[1])
]

# 展示筛选结果统计
st.info(f"筛选后共有 {len(filtered_df)} 条记录，总销售额：¥{filtered_df['总价'].sum():,.2f}")

# 展示表格
display_cols = ['订单号', '分店', '城市', '顾客类型', '性别', '产品类型', '单价', '数量', '总价', '日期', '评分']
st.dataframe(
    filtered_df[display_cols].reset_index(drop=True), 
    use_container_width=True,
    height=400
)

# 页脚信息
st.caption(f"数据更新时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')} | 使用模拟数据")
st.caption("💡 提示：这是一个演示版本，使用的是模拟销售数据")