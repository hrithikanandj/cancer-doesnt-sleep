# Stress tests of the project's headline claims. Base R only. Run from project folder: Rscript r/01_stress_tests.R
set.seed(2026)
out <- file("r/results.txt","w"); say <- function(...) {x<-paste0(...); cat(x,"\n"); cat(x,"\n",file=out); flush(out)}
n <- read.csv("data/nights_scored.csv"); n$night <- as.Date(n$night); n$yr <- as.integer(format(n$night,"%Y"))
g <- read.csv("data/gauntlet_gait_2026.csv"); g$t <- as.POSIXct(g$t, tz="UTC")

say("== 1. Gait trend: does it depend on the start hour? (6pm start was picked after seeing the data)")
gait <- list()
for (m in c("step_length_in","walking_speed_mph","double_support_pct")) for (s in c(0,3,6,9,12)) {
  d <- g[g$metric==m & g$hours_in>=s,]; d <- d[order(d$t),]
  # readings minutes apart are the same walk, so they are not independent: cluster with a 10-min gap
  d$bout <- cumsum(c(TRUE, diff(as.numeric(d$t))>600)); f <- lm(value~hours_in,d)
  B <- replicate(3000,{b<-sample(unique(d$bout),replace=TRUE); dd<-do.call(rbind,lapply(b,function(k)d[d$bout==k,])); if(length(unique(dd$hours_in))<3) NA else coef(lm(value~hours_in,dd))[2]})
  q <- quantile(B,c(.025,.975),na.rm=TRUE)
  gait[[length(gait)+1]] <- data.frame(metric=m,start_hour=s,n=nrow(d),walks=max(d$bout),slope=coef(f)[2],naive_p=summary(f)$coefficients[2,4],lo=q[1],hi=q[2])
}
gait <- do.call(rbind,gait); rownames(gait)<-NULL; write.csv(gait,"r/gait_sensitivity.csv",row.names=FALSE)
gp<-gait; gp[5:8]<-round(gp[5:8],4); for(l in capture.output(print(gp,row.names=FALSE))) say(l)

say("\n== 2. How does this same gait behave on ordinary days? (start 18:00 to next noon, other days Aug-Nov 13 2026)")
raw <- read.csv("data/health_records.csv"); raw <- raw[raw$metric=="step_length_in",]
raw$t <- as.POSIXct(substr(raw$start,1,19),tz="UTC"); raw$value<-as.numeric(raw$value)
raw <- raw[raw$t>=as.POSIXct("2026-08-01",tz="UTC") & raw$t<as.POSIXct("2026-11-16",tz="UTC"),]
slopes<-c(); for(k in 0:105){d0<-as.Date("2026-08-01")+k; s0<-as.POSIXct(paste(d0,"18:00:00"),tz="UTC"); x<-raw[raw$t>=s0 & raw$t<s0+18*3600,]
  if(nrow(x)>=20){x$h<-as.numeric(difftime(x$t,s0,units="hours"));slopes[as.character(d0)]<-coef(lm(value~h,x))[2]}}
ev<-slopes["2026-11-14"]; oth<-slopes[names(slopes)!="2026-11-14"]
say(sprintf("Gauntlet slope %.3f in/hr; %d other windows with >=20 readings; share at least as negative: %.1f%%",ev,length(oth),100*mean(oth<=ev)))

say("\n== 3. Is Isolation Forest adding anything over just sorting by overnight steps?")
n$simple <- rank(-n$steps_00_06,ties.method="min")
print(n[n$is_gauntlet=="True",c("night","anomaly_rank","simple")]); for(l in capture.output(print(n[n$is_gauntlet=="True",c("night","steps_00_06","anomaly_rank","simple")],row.names=FALSE))) cat(l,"\n",file=out)

say("\n== 4. 2026 night vs the other Saturdays of 2026: rank test and effect")
s<-n[n$weekday=="Saturday"&n$yr==2026,]; o<-s$steps_00_06[s$night!=as.Date("2026-11-14")]
say(sprintf("rank p = %.3f (%d of %d at least as high); mean other %.0f, median other %.0f",(sum(o>=4829)+1)/(length(o)+1),sum(o>=4829),length(o),mean(o),median(o)))
s21<-n[n$weekday=="Saturday"&n$yr>=2021&n$is_gauntlet!="True",]; say(sprintf("pooled 2021-26 mean %.0f (the '290' used before)",mean(s21$steps_00_06)))

say("\n== 5. REM after the event")
w<-read.csv("data/whoop/sleeps.csv",check.names=FALSE); nn<-w[w$Nap=="false"&!is.na(w[["REM duration (min)"]]),]; pre<-nn[substr(nn[["Cycle start time"]],1,10)<"2026-11-14",]
r<-pre[["REM duration (min)"]]; say(sprintf("n=%d nights, mean %.1f, sd %.1f, max %.0f; 183 min is z=%.1f, share of nights >=183: %.1f%%",length(r),mean(r),sd(r),max(r),(183-mean(r))/sd(r),100*mean(r>=183)))
close(out)
