"""Create evidence figure from the recorded results."""
import csv
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from datetime import datetime
root=Path(__file__).parent
with (root/'results/indices.csv').open() as f: rows=list(csv.DictReader(f))
with (root/'results/windows.csv').open() as f: windows=list(csv.DictReader(f))
months=[datetime.fromisoformat(r['month']+'-01') for r in rows]
colors={'cement_lime_plaster':'#d08742','mild_steel_long':'#a33b46','clay_building':'#4c8a68','glass':'#007ba6','wood_panels':'#74969d','paints_coatings':'#7e6a9e','concrete_articles':'#5379a7','all_commodities':'#1b2e42'}
labels={'cement_lime_plaster':'Cement/lime/plaster','mild_steel_long':'Mild steel long','clay_building':'Clay building materials','glass':'Glass','wood_panels':'Wood panels','paints_coatings':'Paints/coatings','concrete_articles':'Concrete articles','all_commodities':'Headline WPI'}
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':9,'axes.spines.top':False,'axes.spines.right':False,'axes.labelcolor':'#293b4d','xtick.color':'#293b4d','ytick.color':'#293b4d'})
fig,axs=plt.subplots(2,1,figsize=(8,5.8),layout='constrained',height_ratios=[1.25,1])
for k in labels:
 vals=[100*float(r[k])/float(rows[0][k]) for r in rows]
 axs[0].plot(months,vals,label=labels[k],color=colors[k],lw=2.1 if k=='all_commodities' else 1.15,ls='--' if k=='all_commodities' else '-')
axs[0].set_title('A. National WPI series rebased to April 2022 = 100',loc='left',fontweight='bold')
axs[0].set_ylabel('Index (April 2022 = 100)');axs[0].grid(axis='y',alpha=.2)
axs[0].legend(ncols=4,loc='lower center',bbox_to_anchor=(.5,-.33),frameon=False,fontsize=7)
for p,c in [('balanced','#127c83'),('structural','#b04d36'),('finishing','#675a9e')]:
 q=[r for r in windows if r['profile']==p and r['horizon_months']=='12']
 axs[1].plot([datetime.fromisoformat(r['end']+'-01') for r in q],[float(r['gap_pp']) for r in q],label=p.capitalize(),lw=1.8,color=c)
axs[1].axhline(0,color='#27384b',lw=.8)
axs[1].set_title('B. 12-month basket escalation minus headline WPI',loc='left',fontweight='bold')
axs[1].set_ylabel('Percentage-point gap');axs[1].grid(axis='y',alpha=.2);axs[1].legend(ncols=3,loc='lower center',bbox_to_anchor=(.5,-.29),frameon=False,fontsize=8)
for ax in axs:
 ax.xaxis.set_major_locator(mdates.MonthLocator(bymonth=[1,7]));ax.xaxis.set_major_formatter(mdates.DateFormatter('%b %y'))
fig.savefig(root/'results/material_escalation.png',dpi=170,bbox_inches='tight',facecolor='white')
