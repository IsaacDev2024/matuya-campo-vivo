import java.util.*;

/** Movimiento del despacho sanitario clásico. El protocolo de auxilio decide por separado. */
final class Rescue {
    static final int N=Paths.N, SIZE=N*N;
    static final int[] DIRECTIONS={1,-1,N,-N};
    final Paths grid;
    final double[][] barriers;
    final BitSet lanes=new BitSet(SIZE);

    // El índice, no el reloj del navegador, confirma el avance sobre esta ruta.
    static class Trip {
        String phase="foot";
        double[][] route;
        int index;
    }

    Rescue(Paths grid,double[][] barriers){
        this.grid=grid;
        this.barriers=barriers;
        // Las señales aparecen y se retiran sin reconstruir el A* peatonal.
        List<double[]> walls=new ArrayList<>(Arrays.asList(grid.obstacles));
        if(barriers!=null)Collections.addAll(walls,barriers);
        for(int c=0;c<SIZE;c++){
            if(!Paths.allowed("Ambulancia",grid.kind[c])||grid.cost[c]==0)continue;
            double x=Paths.x(c),y=Paths.y(c);
            double a=Math.abs(x),b=Math.abs(y);
            // Ejes de las calzadas dibujadas. La banda de una vía en la
            // cuadrícula también incluye sus orillas, que no son un carril.
            if(a<9.5&&b<6.5)continue; // Jardines, fuente y andenes de la plaza.
            if(x==0&&y>7.5&&y<14)continue; // Escaleras de la alcaldía.
            if(Math.max(a,b)>56)continue;
            boolean ns=a==0||a==22&&b<=28||a==9.5&&y>=-13&&y<=7;
            boolean ew=b==0||(b==3.5||b==6.5)&&a<=28||
                (y==14.5||y==17.5||b==20.5)&&a<=22;
            if(!ns&&!ew)continue;
            // Espacio para el chasis orientado y su radio de giro. Usar las
            // dimensiones de los muros, sin redondear dos veces a la grilla.
            double rx=ew?.62:.34,ry=ns?.62:.34;
            boolean free=true;
            for(double[] wall:walls){
                if(wall.length==6)continue;  // selva abierta, no es obstáculo
                // En las viviendas la huella peatonal interior omite el
                // alero de la ampliación y los peldaños de la fachada.
                boolean home=wall[2]==.86&&wall[3]==.52;
                double width=home?1.13:wall[2],depth=home?.92:wall[3];
                double dx=Math.max(0,Math.abs(x-wall[0])-width);
                double dy=Math.max(0,Math.abs(y-wall[1])-depth);
                // En el cruce barre un disco, no el cuadrado circunscrito.
                if(ns&&ew?dx*dx+dy*dy<.68*.68:dx<rx&&dy<ry){
                    free=false;break;
                }
            }
            if(free)lanes.set(c);
        }
    }

    // Búsqueda únicamente al despachar. Capas de acceso a pie, vehículo y
    // aproximación a pie. Una casilla cuesta un minuto andando o 1/3 en coche.
    Trip plan(int start,int end,double tx,double ty){
        Trip trip=new Trip();
        if(lanes.isEmpty()||start==end||grid.cost[start]==0||grid.cost[end]==0)return trip;
        int[] dist=new int[3*SIZE],prev=new int[3*SIZE];
        Arrays.fill(dist,Integer.MAX_VALUE);
        PriorityQueue<Paths.Node> open=new PriorityQueue<>();
        dist[start]=0;open.add(new Paths.Node(start,0,0));
        int boarding=Integer.MAX_VALUE;
        while(!open.isEmpty()){
            Paths.Node node=open.poll();
            int id=node.cell(),cell=id%SIZE,leg=id/SIZE,d=node.g();
            if(dist[id]!=d)continue;
            if(cell==end){
                if(leg==0)return trip;
                ArrayList<double[]> route=new ArrayList<>();
                for(int p=id;p!=start;p=prev[p]){
                    if(p/SIZE==1)route.add(new double[]{Paths.x(p%SIZE),Paths.y(p%SIZE)});
                }
                if(route.size()<3)return trip;
                Collections.reverse(route);
                trip.route=route.toArray(double[][]::new);
                trip.phase="access";
                return trip;
            }
            // El personal solo puede recoger el vehículo en la calle accesible
            // más próxima. Ningún vehículo puede ocupar la propia señal.
            boolean drive=leg==1;
            if(drive||leg==0&&d<=boarding&&lanes.get(cell)&&clear(cell,tx,ty)){
                if(!drive)boarding=d;
                offer(open,dist,prev,id,id+SIZE,d);
            }
            if(drive){
                for(int step:DIRECTIONS){
                    int c=cell+step;
                    if(lanes.get(c)&&clear(c,tx,ty))offer(open,dist,prev,id,id+step,d+1);
                }
            }else{
                for(int j=-1;j<=1;j++)for(int i=-1;i<=1;i++){
                    if((i==0&&j==0)||!walkable(cell+i)||!walkable(cell+j*N)||!walkable(cell+i+j*N))continue;
                    offer(open,dist,prev,id,id+i+j*N,d+3);
                }
            }
        }
        return trip;
    }
    boolean walkable(int c){return grid.cost[c]>0&&grid.passable(c);}
    static boolean clear(int c,double tx,double ty){
        return Math.hypot(Paths.x(c)-tx,Paths.y(c)-ty)>=1.5;
    }
    static void offer(PriorityQueue<Paths.Node> open,int[] dist,int[] prev,int from,int to,int d){
        if(d>=dist[to])return;
        dist[to]=d;prev[to]=from;open.add(new Paths.Node(to,d,d));
    }
    static int point(Trip trip,int index){
        return Paths.at(trip.route[index][0],trip.route[index][1]);
    }
    // Se conserva el origen hasta terminar el minuto, igual que en Paths.
    // La cabina tiene más de media celda de voladizo a cada extremo.
    static void reserve(Paths grid,Trip trip,String uid){
        if(trip==null||trip.route==null||"foot".equals(trip.phase))return;
        int i=trip.index,p=point(trip,i);
        int axis=i>0?p-point(trip,i-1):point(trip,1)-p;
        if(Math.abs(axis)!=1&&Math.abs(axis)!=N)return;
        for(int cell=p-axis,j=-1;j<=1;j++,cell+=axis){
            if(grid.owner[cell]==null)grid.owner[cell]=uid;
        }
    }
    void advance(Live.Mind m,Live.Travel v){
        int here=Paths.at(m.x,m.y);
        if(v.ambulance==null)v.ambulance=plan(grid.open(here),grid.open(Paths.at(v.x,v.y)),v.x,v.y);
        Trip trip=v.ambulance;
        if("access".equals(trip.phase)){
            int door=point(trip,0);
            if(!lanes.get(door))trip.phase="foot";
            else if(here!=door||grid.traffic&&!m.placed){
                boolean toward=grid.move(m,Paths.x(door),Paths.y(door));
                if(!toward&&Paths.at(m.x,m.y)!=door)trip.phase="parked";
                m.action="En camino a un herido";
                return;
            }else trip.phase="driving";
        }
        if("driving".equals(trip.phase)){
            m.route=null;
            if(here!=point(trip,trip.index)||!lanes.get(here))trip.phase="parked";
            else{
                for(int i=0;i<3&&trip.index+1<trip.route.length;i++){
                    int next=point(trip,trip.index+1);
                    int delta=Math.abs(next-here);
                    if(!lanes.get(next)||(delta!=1&&delta!=N)||!clear(next,v.x,v.y)){
                        trip.phase="parked";break;
                    }
                    int front=next+next-here;
                    String other=grid.owner[next];
                    if(other==null||other.equals(m.uid))other=grid.owner[front];
                    if(grid.traffic&&other!=null&&!other.equals(m.uid)){
                        m.passage="espera";m.yieldTo=other;
                        // El mismo límite que usa Paths para desbloquear un paso estrecho.
                        if(++m.waiting>=3)trip.phase="parked";
                        break;
                    }
                    grid.place(m,next);
                    trip.index++;here=next;m.waiting=0;
                }
                if(trip.index==trip.route.length-1)trip.phase="parked";
                if(grid.traffic)reserve(grid,trip,m.uid);
                m.action="Ambulancia en camino";
                return;
            }
        }
        boolean moving=grid.move(m,v.x,v.y);
        m.action=moving?"En camino a un herido":"Atendiendo accidente";
    }
}
