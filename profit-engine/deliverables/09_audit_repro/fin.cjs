const F=require('/home/user/sandbox/profit-engine/software/atlas_workbench/src/finance.js');
const cases=[[80000,0.15,48,8000,1],[250000,0.07,60,37500,2],[100000,0.09,60,0,0]];
for (const c of cases) console.log('payment', c.join(','), F.payment(...c).toFixed(6));
console.log('spread 100k 10%->12% 60m adv0', F.spreadCommission(100000,0.10,0.12,60).commission.toFixed(4));
console.log('spread 85k 9.5%->11.5% 60m adv1', F.spreadCommission(85000,0.095,0.115,60,0,1).commission.toFixed(4));
console.log('sellRateForPoints 75k 11% 5pts 48 adv1', F.sellRateForPoints(75000,0.11,0.05,48,0,1).toFixed(8));
// implied-rate bracket cap: true APR ~ 600%
const p=F.payment(10000,6.0,12); console.log('impliedRate for a 600% APR payment ->', F.impliedRate(10000,p,12));
console.log('sellRateForPoints needing >500% ->', F.sellRateForPoints(10000,0.30,3.0,6));
// residual based on net financed amount
const net=F.compareStructures({amount:85000-20000,rate:0.115,n:60,advance:1,fmvResidualPct:0.15});
console.log('with $20k down on $85k (library default equipmentCost=amount): PUT residual', net[2].residual, 'FMV residual', net[3].residual);
const net2=F.compareStructures({amount:85000-20000,equipmentCost:85000,rate:0.115,n:60,advance:1,fmvResidualPct:0.15});
console.log('same, equipmentCost passed as app.html calc() does: PUT residual', net2[2].residual, 'FMV residual', net2[3].residual);
console.log('negative points', F.sellRateForPoints(50000,0.10,-0.2,12));
console.log('amortization with residual ends at', F.amortization(80000,0.15,48,8000,1).at(-1).balance.toFixed(2));
