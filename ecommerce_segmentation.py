"""Educational e-commerce segmentation + recommendations on SYNTHETIC transactions."""
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import silhouette_score
from sklearn.metrics.pairwise import cosine_similarity

HERE=Path(__file__).resolve().parent
rng=np.random.default_rng(41)
products=['Notebook','Headphones','Water Bottle','Backpack','Mouse','Keyboard','Desk Lamp','Travel Mug','USB Hub','Phone Stand','Planner','Webcam']
categories=['Stationery','Electronics','Lifestyle','Travel','Electronics','Electronics','Home','Lifestyle','Electronics','Electronics','Stationery','Electronics']
prices=[9,65,16,42,25,48,34,22,19,13,12,72]
customers=np.arange(1001,1181)
rows=[];invoice=50001
for cust in customers:
    group=int(rng.integers(0,4))
    visits=int(rng.integers(2,8) if group==0 else rng.integers(8,19) if group==1 else rng.integers(3,11) if group==2 else rng.integers(12,26))
    for _ in range(visits):
        invoice+=1
        day=int(rng.integers(0,90) if group in [1,3] else rng.integers(15,180))
        for _ in range(int(rng.integers(1,4))):
            i=int(rng.integers(0,len(products))); qty=int(rng.integers(1,3 if group in [0,2] else 5))
            rows.append([invoice,cust,str(pd.Timestamp('2026-09-01')+pd.Timedelta(days=180-day)),products[i],categories[i],qty,prices[i]])
raw=pd.DataFrame(rows,columns=['Invoice_ID','Customer_ID','Invoice_Date','Product','Category','Quantity','Unit_Price'])
raw=pd.concat([raw,raw.iloc[[0]]],ignore_index=True)
raw.loc[3,'Quantity']=0
raw.to_csv(HERE/'transactions_raw.csv',index=False)
df=raw.drop_duplicates().copy()
df['Invoice_Date']=pd.to_datetime(df['Invoice_Date'])
df=df[(df['Quantity']>0)&(df['Unit_Price']>0)&df['Customer_ID'].notna()].copy()
df['Total_Amount']=df['Quantity']*df['Unit_Price']
df.to_csv(HERE/'transactions_cleaned.csv',index=False)
reference=df['Invoice_Date'].max()+pd.Timedelta(days=1)
rfm=df.groupby('Customer_ID').agg(Recency=('Invoice_Date',lambda s:(reference-s.max()).days),Frequency=('Invoice_ID','nunique'),Monetary=('Total_Amount','sum'),Orders=('Invoice_ID','nunique'),Items=('Quantity','sum')).reset_index()
rfm['Average_Order_Value']=rfm['Monetary']/rfm['Orders']
cols=['Recency','Frequency','Monetary']
scaler=StandardScaler(); X=scaler.fit_transform(np.log1p(rfm[cols]))
ks=range(2,9); scores=[];inertias=[]
for k in ks:
    m=KMeans(n_clusters=k,random_state=42,n_init=10).fit(X)
    scores.append(silhouette_score(X,m.labels_));inertias.append(m.inertia_)
selected=int(list(ks)[int(np.argmax(scores))]);model=KMeans(n_clusters=selected,random_state=42,n_init=10)
rfm['Cluster']=model.fit_predict(X)
summary=rfm.groupby('Cluster').agg(Customers=('Customer_ID','count'),Mean_Recency=('Recency','mean'),Mean_Frequency=('Frequency','mean'),Mean_Monetary=('Monetary','mean')).round(2)
# Descriptive labels are assigned from cluster statistics, not presumed truths.
rank=summary['Mean_Monetary'].rank(method='first')
labels={i:('High Value' if rank[i]==len(summary) else 'Occasional Buyers' if rank[i]==1 else 'Regular Customers') for i in summary.index}
rfm['Segment_Name']=rfm['Cluster'].map(labels)
rfm.to_csv(HERE/'customer_features_segments.csv',index=False)
summary['Segment_Name']=summary.index.map(labels);summary.to_csv(HERE/'segment_profiles.csv')
plt.figure(figsize=(7,4));plt.plot(list(ks),inertias,marker='o');plt.xlabel('Number of clusters');plt.ylabel('Inertia');plt.title('Elbow analysis');plt.tight_layout();plt.savefig(HERE/'01_elbow.png',dpi=150);plt.close()
plt.figure(figsize=(7,4));plt.plot(list(ks),scores,marker='o');plt.xlabel('Number of clusters');plt.ylabel('Silhouette score');plt.title('Silhouette selection');plt.tight_layout();plt.savefig(HERE/'02_silhouette.png',dpi=150);plt.close()
plt.figure(figsize=(7,4));plt.scatter(rfm['Frequency'],rfm['Monetary'],c=rfm['Cluster'],cmap='viridis',alpha=.75);plt.xlabel('Frequency');plt.ylabel('Monetary');plt.title('Customer segments');plt.tight_layout();plt.savefig(HERE/'03_customer_clusters.png',dpi=150);plt.close()
plt.figure(figsize=(7,4));plt.hist(rfm['Monetary'],bins=20,edgecolor='black');plt.xlabel('Monetary');plt.title('Customer spend distribution');plt.tight_layout();plt.savefig(HERE/'04_monetary_histogram.png',dpi=150);plt.close()
plt.figure(figsize=(7,4));plt.bar(summary.index.astype(str),summary['Customers']);plt.xlabel('Cluster');plt.ylabel('Customers');plt.title('Customers per segment');plt.tight_layout();plt.savefig(HERE/'05_segment_sizes.png',dpi=150);plt.close()
# Product-to-product cosine similarity from customer purchase quantities.
pivot=df.pivot_table(index='Customer_ID',columns='Product',values='Quantity',aggfunc='sum',fill_value=0)
sim=pd.DataFrame(cosine_similarity(pivot.T),index=pivot.columns,columns=pivot.columns)
sim.to_csv(HERE/'product_similarity.csv')
def recommend_products(customer_id,top_n=5):
    """Recommend products similar to purchases, excluding products already purchased."""
    if customer_id not in pivot.index: return []
    owned=pivot.loc[customer_id]; bought=owned[owned>0]
    if bought.empty:return []
    ranking=sim[bought.index].dot(bought)
    ranking=ranking.drop(index=bought.index)
    return ranking.sort_values(ascending=False).head(top_n).index.tolist()
print('Raw records:',len(raw),'Clean records:',len(df),'Customers:',len(rfm))
print('Best k:',selected,'Silhouette:',round(max(scores),3))
print(summary.to_string())
print('Example recommendations for customer 1001:',recommend_products(1001))
print('Data are synthetic; recommendations are illustrative, not personalized production advice.')
