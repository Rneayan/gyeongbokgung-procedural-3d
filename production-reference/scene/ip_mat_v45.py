"""v45 잎 재질. Pigment 색을 쓰고, 잎맥·앞뒤 색 차이·빛 투과를 더한다"""
import bpy
def leaf(name='나뭇잎 활엽',needle=False):
    m=bpy.data.materials.get(name) or bpy.data.materials.new(name);m.use_nodes=True;t=m.node_tree;t.nodes.clear();N,L=t.nodes,t.links
    def nd(k,**a):
        x=N.new('ShaderNode'+k)
        for i,v in a.items():setattr(x,i,v)
        return x
    def ma(op,a,b=0.):
        x=nd('Math',operation=op)
        for s,v in zip(x.inputs,(a,b)):
            if isinstance(v,(int,float)):s.default_value=v
            else:L.new(v,s)
        return x.outputs[0]
    def rg(v,a,b,lo,hi):
        x=nd('MapRange',interpolation_type='SMOOTHSTEP');L.new(v,x.inputs[0])
        for i,q in enumerate((a,b,lo,hi)):x.inputs[i+1].default_value=q
        return x.outputs[0]
    col=nd('Attribute',attribute_name='Pigment').outputs['Color'];oi=nd('ObjectInfo').outputs['Random'];g=nd('NewGeometry');hs=nd('HueSaturation');L.new(rg(oi,0,1,.490,.506),hs.inputs['Hue']);L.new(rg(oi,0,1,.93,1.07),hs.inputs['Value']);L.new(col,hs.inputs['Color']);c=hs.outputs[0]
    p=nd('BsdfPrincipled');o=nd('OutputMaterial');p.inputs['Specular IOR Level'].default_value=.34 if not needle else .30
    if needle:L.new(c,p.inputs['Base Color']);p.inputs['Roughness'].default_value=.48;k=.16;tc=(1.,.95,.45,1)
    else:
        s=nd('SeparateXYZ');L.new(nd('Attribute',attribute_name='잎좌표').outputs['Vector'],s.inputs[0]);u,v=s.outputs[0],ma('ABSOLUTE',s.outputs[1])
        mid=rg(v,.0,.09,1.,0.);sv=ma('ABSOLUTE',ma('SINE',ma('MULTIPLY',ma('SUBTRACT',u,ma('MULTIPLY',v,.22)),29.)));side=rg(sv,.0,.24,1.,0.);vn=ma('MAXIMUM',mid,ma('MULTIPLY',side,.55))
        mx=nd('Mix',data_type='RGBA',blend_type='MIX');L.new(ma('MULTIPLY',vn,.28),mx.inputs[0]);L.new(c,mx.inputs[6]);li=nd('Mix',data_type='RGBA',blend_type='MULTIPLY');li.inputs[0].default_value=1;L.new(c,li.inputs[6]);li.inputs[7].default_value=(1.7,1.6,1.4,1);L.new(li.outputs[2],mx.inputs[7])
        bk=nd('Mix',data_type='RGBA',blend_type='MIX');L.new(g.outputs['Backfacing'],bk.inputs[0]);L.new(mx.outputs[2],bk.inputs[6]);b2=nd('Mix',data_type='RGBA',blend_type='MULTIPLY');b2.inputs[0].default_value=1;L.new(mx.outputs[2],b2.inputs[6]);b2.inputs[7].default_value=(1.32,1.22,1.45,1);L.new(b2.outputs[2],bk.inputs[7]);c=bk.outputs[2];L.new(c,p.inputs['Base Color'])
        L.new(ma('ADD',rg(g.outputs['Backfacing'],0,1,.42,.68),ma('MULTIPLY',ma('SUBTRACT',s.outputs[2],.5),.10)),p.inputs['Roughness']);kz=ma('ADD',.42,ma('MULTIPLY',ma('SUBTRACT',s.outputs[2],.5),.10));b=nd('Bump');b.inputs['Strength'].default_value=.45;b.inputs['Distance'].default_value=.003;L.new(ma('MULTIPLY',vn,-1.),b.inputs['Height']);L.new(b.outputs[0],p.inputs['Normal']);k=.42;tc=(1.,.96,.42,1)
    tr=nd('BsdfTranslucent');q=nd('Mix',data_type='RGBA',blend_type='MULTIPLY');q.inputs[0].default_value=1;L.new(c,q.inputs[6]);q.inputs[7].default_value=tuple(x*(2.4 if not needle else 1.6) for x in tc[:3])+(1,);L.new(q.outputs[2],tr.inputs[0]);x=nd('MixShader');x.inputs[0].default_value=k;needle or L.new(kz,x.inputs[0]);L.new(p.outputs[0],x.inputs[1]);L.new(tr.outputs[0],x.inputs[2]);L.new(x.outputs[0],o.inputs[0]);return m
def mesh(name,wood,leafd,wmat,lmat):
    """wood: (점, 면 칸 수, 꼭짓점 번호, 색, 부드러움) 줄기 그대로 / leafd: ip_v45.cat의 결과"""
    import numpy as np
    wv,wlt,wlv,wc,wmi=wood;V,F3,F4,C,U=leafd;n=len(wv);co=np.r_[wv,V].astype('f');lv=np.r_[wlv,(F4+n).ravel(),(F3+n).ravel()].astype('i');lt=np.r_[wlt,np.full(len(F4),4),np.full(len(F3),3)].astype('i')
    me=bpy.data.meshes.new(name);me.vertices.add(len(co));me.vertices.foreach_set('co',co.ravel());me.loops.add(len(lv));me.loops.foreach_set('vertex_index',lv);me.polygons.add(len(lt));me.polygons.foreach_set('loop_start',np.r_[0,np.cumsum(lt)[:-1]].astype('i'));me.polygons.foreach_set('loop_total',lt)
    for m in list(wmat)+[lmat]:me.materials.append(m)
    me.polygons.foreach_set('material_index',np.r_[wmi,np.full(len(F4)+len(F3),len(wmat))].astype('i'));me.polygons.foreach_set('use_smooth',np.ones(len(lt),bool))
    a=me.color_attributes.new('Pigment','FLOAT_COLOR','POINT');a.data.foreach_set('color',np.c_[np.r_[wc,C],np.ones(len(co))].astype('f').ravel());a=me.attributes.new('잎좌표','FLOAT_VECTOR','POINT');a.data.foreach_set('vector',np.r_[np.zeros((n,3)),U].astype('f').ravel());me.update(calc_edges=True);return me
