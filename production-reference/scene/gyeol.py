"""v28 붓결 좌표: 면마다 어긋나던 붓결 그림을 이어 준다.
예전 식은 세계 좌표에 면의 접선을 곱했다. 원점에서 멀수록 면이 조금만 기울어도 그림이 통째로 밀려 돌 윗면이 삼각형으로 갈라져 보였다.
새 식은 눕힌 면은 (x,y), 세운 면은 (x나 y, 높이÷기울기)를 쓴다. 접선 T와 B는 노말맵에 쓰이므로 그대로 둔다."""
import bpy
def fix():
    n_=0
    for g in bpy.data.node_groups:
        if g.type!='SHADER' or 'UV' not in [s.name for s in g.interface.items_tree] or '조각마다' not in [s.name for s in g.interface.items_tree] or g.get('붓결 이음'):continue
        N,L=g.nodes,g.links;comb=next(n for n in N if n.type=='COMBXYZ');att=next((n for n in N if n.type=='ATTRIBUTE'),None);geo=next(n for n in N if n.type=='NEW_GEOMETRY')
        def m(op,a,b=None,c=None):
            q=N.new('ShaderNodeMath');q.operation=op
            for i,v in enumerate((a,b,c)):
                if v is None:continue
                if isinstance(v,(int,float)):q.inputs[i].default_value=v
                else:L.new(v,q.inputs[i])
            return q.outputs[0]
        lerp=lambda a,b,f:m('ADD',m('MULTIPLY',a,m('SUBTRACT',1.,f)),m('MULTIPLY',b,f))
        P,Q=N.new('ShaderNodeSeparateXYZ'),N.new('ShaderNodeSeparateXYZ');L.new(geo.outputs['Position'],P.inputs[0]);L.new(geo.outputs['True Normal'],Q.inputs[0]);x,y,z=P.outputs;nx,ny,nz=Q.outputs
        flat=m('GREATER_THAN',m('ABSOLUTE',nz),.92);side=m('GREATER_THAN',m('ABSOLUTE',nx),m('ABSOLUTE',ny));s=m('MAXIMUM',m('SQRT',m('SUBTRACT',1.,m('MINIMUM',m('MULTIPLY',nz,nz),1.))),.38)
        u=lerp(lerp(x,y,side),x,flat);v=lerp(m('DIVIDE',z,s),y,flat);k=att.outputs['Fac'] if att else 0.
        U,V=(lerp(u,v,k),lerp(v,u,k)) if att else (u,v)
        for i,w in((0,U),(1,V)):   # 마지막 ADD(좌표÷크기 + 조각 난수)의 좌표 쪽만 바꾼다
            add=comb.inputs[i].links[0].from_node;div=next(l.from_node for l in add.inputs[0].links+add.inputs[1].links if l.from_node.type=='MATH' and l.from_node.operation=='DIVIDE');L.new(w,div.inputs[0])
        g['붓결 이음']=1;n_+=1
    print('붓결 이음',n_)
