package com.qr.service;
import com.qr.repository.Store;import org.springframework.stereotype.Service;import java.util.*;
/** 查询层使用预计算指数，不在页面请求中重跑 NLP。 */
@Service public class QueryService {
 public final Store s;public QueryService(Store s){this.s=s;}
 public String latest(){return "SELECT * FROM (SELECT q.product_id,q.period_start,q.qi,q.grade,q.sample_size,q.param_version,ROW_NUMBER() OVER (PARTITION BY q.product_id ORDER BY q.period_start DESC,q.computed_at DESC,q.id DESC) rn FROM quality_index q) t WHERE t.rn=1";}
 /** 预警扫描需要 dim_scores 与 period_end，不能复用收窄后的 latest()。批量任务，走全列窗口函数即可。 */
 public String latestFull(){return "SELECT * FROM (SELECT q.*,ROW_NUMBER() OVER (PARTITION BY q.product_id ORDER BY q.period_start DESC,q.computed_at DESC,q.id DESC) rn FROM quality_index q) t WHERE t.rn=1";}
 public Map<String,Object> products(String keyword,String category,int page){
  String where=" WHERE p.status=1 AND p.name LIKE ?";List<Object>a=new ArrayList<>();a.add("%"+keyword+"%");if(!category.isBlank()){where+=" AND p.category_id=?";a.add(category);}
  long total=s.count("SELECT COUNT(*) FROM product p"+where,a.toArray());a.add(20);a.add(Math.max(0,page-1)*20);
  var rows=s.list("SELECT p.*,c.name category_name,su.name supplier_name,q.qi,q.grade,q.sample_size,q.param_version FROM product p JOIN category c ON c.id=p.category_id LEFT JOIN supplier su ON su.id=p.supplier_id LEFT JOIN ("+latest()+") q ON p.id=q.product_id"+where+" ORDER BY CASE WHEN p.scenario<>'' THEN 0 ELSE 1 END,p.id LIMIT ? OFFSET ?",a.toArray());return Map.of("items",rows,"total",total,"page",page);
 }
 private final Map<String,Object[]> cache=new java.util.concurrent.ConcurrentHashMap<>();
  private static final long TTL_MS=15000L;
  @SuppressWarnings("unchecked")
  public Map<String,Object> overview(String category,boolean refresh){
   Object[] hit=cache.get(category);
   if(!refresh&&hit!=null&&System.currentTimeMillis()-(Long)hit[0]<TTL_MS)return (Map<String,Object>)hit[1];
  String where=category.isBlank()?"":" WHERE p.category_id=?";Object[] args=category.isBlank()?new Object[]{}:new Object[]{category};
  var stats=s.one("SELECT COUNT(*) products,COALESCE(AVG(q.qi),0) average_qi FROM product p LEFT JOIN ("+latest()+") q ON q.product_id=p.id"+where,args);
  stats.putAll(counts());
   stats.putAll(compare(where,args));
   var trend=trendStats(where,args);
  var rank=s.list("SELECT c.name,AVG(q.qi) qi,COUNT(*) products FROM ("+latest()+") q JOIN product p ON p.id=q.product_id JOIN category c ON c.id=p.category_id"+where+" GROUP BY c.name ORDER BY qi ASC LIMIT 8",args);
  var out=Map.of("stats",stats,"trend",trend,"ranking",rank,"alerts",s.list("SELECT a.*,p.name product_name FROM alert a JOIN product p ON p.id=a.product_id ORDER BY a.created_at DESC LIMIT 8"),"disclosure","文本来自 yf_amazon；时间归一化至 2026-11-09；供应商为合成数据；S-01～05 为模拟剧本","period","按月预计算，图表展示月度趋势");
  cache.put(category,new Object[]{System.currentTimeMillis(),out});
  return out;
 }
  private volatile Map<String,Object> countsCache;
  private volatile long countsAt;
  private Map<String,Object> counts(){
   long now=System.currentTimeMillis();
   if(countsCache!=null&&now-countsAt<60000L)return countsCache;
   var c=s.one("SELECT (SELECT COUNT(*) FROM review) reviews,(SELECT COUNT(*) FROM alert WHERE status=0) pending,(SELECT COUNT(*) FROM alert WHERE created_at>=?) weekly_alerts,(SELECT COUNT(*) FROM alert WHERE status=0 AND created_at<?) overdue",java.sql.Timestamp.valueOf(java.time.LocalDateTime.now().minusDays(7)),java.sql.Timestamp.valueOf(java.time.LocalDateTime.now().minusDays(3)));
   countsCache=c;countsAt=now;return c;
  }
  private Map<String,Object> compare(String where,Object[] args){
   var rows=s.list("SELECT q.period_start,AVG(q.qi) qi FROM quality_index q JOIN product p ON p.id=q.product_id"+where+" GROUP BY q.period_start ORDER BY q.period_start DESC LIMIT 2",args);
   double cur=rows.size()>0?((Number)rows.get(0).get("qi")).doubleValue():0;
   double prev=rows.size()>1?((Number)rows.get(1).get("qi")).doubleValue():cur;
   var m=new java.util.LinkedHashMap<String,Object>();
   m.put("qi_this",Math.round(cur*100)/100.0);m.put("qi_prev",Math.round(prev*100)/100.0);m.put("qi_delta",Math.round((cur-prev)*100)/100.0);
   var al=s.one("SELECT (SELECT COUNT(*) FROM alert WHERE created_at>=?) cur,(SELECT COUNT(*) FROM alert WHERE created_at>=? AND created_at<?) prev",java.sql.Timestamp.valueOf(java.time.LocalDateTime.now().minusDays(7)),java.sql.Timestamp.valueOf(java.time.LocalDateTime.now().minusDays(14)),java.sql.Timestamp.valueOf(java.time.LocalDateTime.now().minusDays(7)));
   m.put("alerts_delta",((Number)al.get("cur")).longValue()-((Number)al.get("prev")).longValue());
   return m;
  }
  private java.util.List<Map<String,Object>> trendStats(String where,Object[] args){
   var rows=s.list("SELECT q.period_start,q.qi FROM quality_index q JOIN product p ON p.id=q.product_id"+where+" ORDER BY q.period_start",args);
   var by=new java.util.TreeMap<String,java.util.List<Double>>();
   for(var r:rows){String k=String.valueOf(r.get("period_start"));by.computeIfAbsent(k,x->new java.util.ArrayList<>()).add(((Number)r.get("qi")).doubleValue());}
   var out=new java.util.ArrayList<Map<String,Object>>();
   for(var e:by.entrySet()){
    var v=e.getValue();java.util.Collections.sort(v);int n=v.size();double sum=0;for(double d:v)sum+=d;
    var m=new java.util.LinkedHashMap<String,Object>();
    m.put("period_start",e.getKey());m.put("products",n);m.put("qi",Math.round(sum/n*100)/100.0);
    m.put("p10",Math.round(pct(v,0.10)*100)/100.0);m.put("p50",Math.round(pct(v,0.50)*100)/100.0);m.put("p90",Math.round(pct(v,0.90)*100)/100.0);
    out.add(m);
   }
   return out;
  }
  private static double pct(java.util.List<Double> v,double p){int n=v.size();if(n==0)return 0;int i=(int)Math.round(p*(n-1));return v.get(Math.max(0,Math.min(n-1,i)));}
 public Map<String,Object> profile(long id){
  var p=s.one("SELECT p.*,c.name category_name,su.name supplier_name FROM product p JOIN category c ON c.id=p.category_id LEFT JOIN supplier su ON su.id=p.supplier_id WHERE p.id=?",id);
  var qs=s.list("SELECT * FROM quality_index WHERE product_id=? ORDER BY period_start DESC,computed_at DESC,id DESC",id);for(var q:qs)q.put("dims",s.parse(q.get("dim_scores")));
  var dist=s.list("SELECT a.sentiment,COUNT(*) n FROM review r JOIN review_analysis a ON r.id=a.review_id WHERE r.product_id=? GROUP BY a.sentiment",id);
  var comments=reviews(id,"","","",1);
  Map<String,Long> keywords=new TreeMap<>();for(var r:s.list("SELECT a.aspects_json FROM review r JOIN review_analysis a ON r.id=a.review_id WHERE r.product_id=? AND a.sentiment=-1",id)){List<Map<String,Object>> aspects=s.parse(r.get("aspects_json"));for(var x:aspects)keywords.merge(x.get("word").toString(),1L,Long::sum);}
  var ex=extras(p,qs);
  Map<String,Object> out=new LinkedHashMap<>();
  out.put("product",p);out.put("indices",qs);out.put("distribution",dist);out.put("comments",comments);out.put("keywords",keywords);
  out.putAll(ex);
  out.put("summary",qs.isEmpty()?"暂无分析结果，请到评论挖掘创建任务。":"质量指数依据六维方面情感加权计算；低样本量结果仅供参考。点击维度可查看评论证据。");
  return out;
 }
 /** 分位、同类均值与环比：让 62 分这种绝对值有参照系。 */
 private Map<String,Object> extras(Map<String,Object> p,List<Map<String,Object>> qs){
  double qi=qs.isEmpty()?0:((Number)qs.get(0).get("qi")).doubleValue();
  long peers=0,pct=0;double catAvg=0;
  var ps=s.one("SELECT COUNT(*) total,COALESCE(SUM(CASE WHEN q.qi<=? THEN 1 ELSE 0 END),0) below,COALESCE(AVG(q.qi),0) avg_qi FROM ("+latest()+") q JOIN product p ON p.id=q.product_id WHERE p.category_id=?",qi,p.get("category_id"));
  if(ps!=null){peers=((Number)ps.getOrDefault("total",0)).longValue();long below=((Number)ps.getOrDefault("below",0)).longValue();pct=peers>0?Math.round(100.0*below/peers):0;catAvg=((Number)ps.getOrDefault("avg_qi",0)).doubleValue();}
  Map<String,Object> catDims=new LinkedHashMap<>();
  try{for(var r:s.list("SELECT code,avg_score FROM category_dim_avg WHERE category_id=?",p.get("category_id")))catDims.put(String.valueOf(r.get("code")),Math.round(((Number)r.get("avg_score")).doubleValue()*1000)/1000.0);}catch(Exception ignore){}

  double delta=0,prev=0;
  if(qs.size()>1){prev=((Number)qs.get(1).get("qi")).doubleValue();delta=Math.round((qi-prev)*100)/100.0;}
  Map<String,Object> m=new LinkedHashMap<>();
  m.put("percentile",pct);m.put("peers",peers);m.put("category_avg_qi",Math.round(catAvg*100)/100.0);
  m.put("category_dims",catDims);m.put("delta",delta);m.put("prev_qi",prev);return m;
 }
 public Map<String,Object> reviews(long pid,String dimension,String sentiment,String fake,int page){
  String where=" WHERE 1=1";List<Object>a=new ArrayList<>();if(pid>0){where+=" AND r.product_id=?";a.add(pid);}if(!sentiment.isBlank()){where+=" AND a.sentiment=?";a.add(Integer.parseInt(sentiment));}if(!dimension.isBlank()){if(!Set.of("quality","appearance","logistics","service","value","package").contains(dimension))throw new IllegalArgumentException("未知维度");where+=" AND a.aspects_json LIKE ?";a.add("%\"dimension\":\""+dimension+"\"%");}if(fake.equals("1"))where+=" AND a.fake_prob>=0.3";if(fake.equals("0"))where+=" AND a.fake_prob<0.3";
  String from=" FROM review r LEFT JOIN review_analysis a ON a.review_id=r.id";long total=s.count("SELECT COUNT(*)"+from+where,a.toArray());a.add(20);a.add(Math.max(0,page-1)*20);
  var rows=s.list("SELECT r.*,a.sentiment,a.confidence,a.fake_prob,a.fake_reason,a.aspects_json,a.model_version"+from+where+" ORDER BY r.review_time DESC,r.id DESC LIMIT ? OFFSET ?",a.toArray());
  for(var r:rows){r.put("aspects",r.get("aspects_json")==null?List.of():s.parse(r.get("aspects_json")));r.put("hits",r.get("fake_reason")==null?List.of():s.parse(r.get("fake_reason")));}
  return Map.of("items",rows,"total",total,"page",page);
 }
}
