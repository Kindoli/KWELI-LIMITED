-- Invented records for local development only. Never load into staging or production.
-- password_hash values are placeholders and cannot be used to log in. The Phase 3 seed command creates real ones.
INSERT INTO users (id,email,full_name,phone,password_hash,country_code,email_verified_at,phone_verified_at) VALUES
 ('00000000-0000-4000-8000-000000000001','admin@example.test','Dev Admin','+256700000001','!','UG',now(),now()),
 ('00000000-0000-4000-8000-000000000002','reviewer@example.test','Dev Reviewer','+256700000002','!','UG',now(),now()),
 ('00000000-0000-4000-8000-000000000003','surveyor@example.test','Dev Surveyor','+256700000003','!','UG',now(),now()),
 ('00000000-0000-4000-8000-000000000004','seller@example.test','Dev Seller','+256700000004','!','UG',now(),now()),
 ('00000000-0000-4000-8000-000000000005','buyer@example.test','Dev Buyer','+447700900005','!','GB',now(),now());
INSERT INTO user_roles (user_id,role) VALUES
 ('00000000-0000-4000-8000-000000000001','admin'),('00000000-0000-4000-8000-000000000001','finance'),('00000000-0000-4000-8000-000000000002','reviewer'),
 ('00000000-0000-4000-8000-000000000003','partner'),('00000000-0000-4000-8000-000000000004','seller'),('00000000-0000-4000-8000-000000000005','buyer');
INSERT INTO seller_profiles (id,category,display_name,slug,legal_name,country_code,contact_email,contact_phone) VALUES
 ('10000000-0000-4000-8000-000000000001','agency','Sample Agency','sample-agency','Sample Agency (fictional)','UG','seller@example.test','+256700000004');
INSERT INTO seller_members VALUES ('10000000-0000-4000-8000-000000000001','00000000-0000-4000-8000-000000000004','owner',now());
INSERT INTO properties (id,slug,seller_id,created_by,category_code,status,title,description,location_label,price,tenure,land_size_sqm,land_size_unit,bedrooms,bathrooms,is_luxury,has_title,has_encumbrances,has_occupants,published_at,expires_at) VALUES
 ('20000000-0000-4000-8000-000000000001','sample-25-decimals-kira-1','10000000-0000-4000-8000-000000000001','00000000-0000-4000-8000-000000000004','residential_land','published','Sample: 25 decimals in Kira','Fictional listing for development. Level plot near a tarmac road.','Kira Town, Wakiso',180000000,'mailo',1011.71,'decimal',NULL,NULL,false,true,false,false,now(),now()+interval '90 days'),
 ('20000000-0000-4000-8000-000000000002','sample-villa-entebbe-2','10000000-0000-4000-8000-000000000001','00000000-0000-4000-8000-000000000004','villa','published','Sample: five-bedroom villa in Entebbe','Fictional listing for development. Garden and lake view.','Entebbe Town, Wakiso',1900000000,'freehold',2023.43,'decimal',5,4,true,true,false,false,now(),now()+interval '90 days'),
 ('20000000-0000-4000-8000-000000000003',NULL,'10000000-0000-4000-8000-000000000001','00000000-0000-4000-8000-000000000004','house','draft','Sample: unfinished draft',NULL,NULL,NULL,NULL,NULL,NULL,3,NULL,false,NULL,NULL,NULL,NULL,NULL);
INSERT INTO property_locations (property_id,location_id,district_id,address_private,latitude,longitude,public_latitude,public_longitude)
 SELECT p.id::uuid, l.id, l.district_id, 'Fictional address', p.la, p.lo, round(p.la+0.004,3), round(p.lo-0.003,3)
 FROM (VALUES ('20000000-0000-4000-8000-000000000001','Kira Town',0.397000,32.640000),('20000000-0000-4000-8000-000000000002','Entebbe Town',0.052000,32.463000)) p(id,loc,la,lo) JOIN locations l ON l.name=p.loc;
INSERT INTO property_amenities VALUES ('20000000-0000-4000-8000-000000000001','road_tarmac'),('20000000-0000-4000-8000-000000000002','lake_view'),('20000000-0000-4000-8000-000000000002','garden');
INSERT INTO seller_verification_records (seller_id,status,submitted_by,performed_by,performed_at,scope_checked,limitations,valid_until) VALUES
 ('10000000-0000-4000-8000-000000000001','passed','00000000-0000-4000-8000-000000000004','00000000-0000-4000-8000-000000000002',now(),'Identity and business documents (fictional)','Does not prove ownership of any property',current_date+365);
INSERT INTO verification_records (id,property_id,check_type,status,requested_by,performed_by,performed_at,registry_search_date,scope_checked,public_summary,limitations,valid_until) VALUES
 ('30000000-0000-4000-8000-000000000001','20000000-0000-4000-8000-000000000002','document_review','passed','00000000-0000-4000-8000-000000000001','00000000-0000-4000-8000-000000000002',now(),current_date,'Title and registry search','Documents matched the search on the date shown','Not a guarantee of ownership',current_date+90),
 ('30000000-0000-4000-8000-000000000002','20000000-0000-4000-8000-000000000002','inspection','passed','00000000-0000-4000-8000-000000000001','00000000-0000-4000-8000-000000000003',now(),NULL,'Site visit','Property seen and matches the listing','Boundaries were not surveyed',current_date+180);
INSERT INTO inspection_records (verification_id,inspected_on,inspector_name,location_matches,occupants_observed) VALUES ('30000000-0000-4000-8000-000000000002',current_date,'Dev Surveyor',true,false);
INSERT INTO verification_records (property_id,check_type,status,requested_by,performed_by,performed_at,scope_checked,public_summary,limitations,valid_until) VALUES
 ('20000000-0000-4000-8000-000000000002','kweli_verified','passed','00000000-0000-4000-8000-000000000002','00000000-0000-4000-8000-000000000001',now(),'All three checks','All three checks are current','Not a guarantee of ownership',current_date+900);
INSERT INTO commission_agreements (id,seller_id,commission_type,percentage,due_event,signed_on,signed_document_key,starts_on,status,created_by) VALUES
 ('40000000-0000-4000-8000-000000000001','10000000-0000-4000-8000-000000000001','percentage',3,'sale_agreement_signed',current_date,'dev/agreement.pdf',current_date,'active','00000000-0000-4000-8000-000000000001');
INSERT INTO enquiries (id,property_id,seller_id,buyer_user_id,buyer_name,buyer_email,buyer_country_code,message,status,introduced_at) VALUES
 ('50000000-0000-4000-8000-000000000001','20000000-0000-4000-8000-000000000001','10000000-0000-4000-8000-000000000001','00000000-0000-4000-8000-000000000005','Dev Buyer','buyer@example.test','GB','Is this plot still available?','introduced',now());
INSERT INTO transactions (id,property_id,seller_id,enquiry_id,commission_agreement_id,status,sale_price,agreement_signed_on,completed_on,created_by) VALUES
 ('60000000-0000-4000-8000-000000000001','20000000-0000-4000-8000-000000000001','10000000-0000-4000-8000-000000000001','50000000-0000-4000-8000-000000000001','40000000-0000-4000-8000-000000000001','completed',350000000,current_date,current_date,'00000000-0000-4000-8000-000000000001');
INSERT INTO commission_records (id,transaction_id,commission_agreement_id,terms_snapshot,expected_amount,due_amount,currency,status,due_on) VALUES
 ('70000000-0000-4000-8000-000000000001','60000000-0000-4000-8000-000000000001','40000000-0000-4000-8000-000000000001','{"type":"percentage","percentage":"3.000"}',10500000,10500000,'UGX','part_paid',current_date+14);
INSERT INTO payment_records (commission_record_id,amount,currency,method,status,paid_at,confirmed_by,confirmed_at) VALUES
 ('70000000-0000-4000-8000-000000000001',4000000,'UGX','bank_transfer','confirmed',now(),'00000000-0000-4000-8000-000000000001',now());
