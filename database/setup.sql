drop table if exists users cascade;
drop table if exists user_auth cascade;
drop table if exists healthcare_provider cascade;
drop table if exists doctors cascade;
drop table if exists patient cascade;
drop table if exists upload cascade;
drop table if exists upload_access cascade;
drop table if exists xray_image cascade;
drop table if exists messages cascade;

create table users (
	user_id int, --PK so forced to be unique.
	first_name varchar(50)
		constraint users_first_name_NN not null,
	last_name varchar(50),
	date_of_birth date
		constraint users_DOB_NN not null
		constraint users_dob_future_Check check (date_of_birth <= CURRENT_DATE),
	address varchar(255),
	doctor boolean
		default false,
	patient boolean
		default false,
	email varchar(255)
		constraint users_email_NN not null
		constraint users_email_unique unique,
	gender char(2) -- M, F , NB
		constraint user_gender_NN not null,

	--PK
	constraint users_PK primary key (user_id)
	-- FK
);

create table user_auth(
	auth_id serial,
	user_id int
		constraint userAuth_userID_NN not null,
	username varchar(100)
		constraint userAuth_UN_NN not null
		constraint userAuth_UN_unqiue unique,
	email varchar(255)
		constraint userAuth_email_NN not null
		constraint userAuth_email_unique unique,
	password_hash text
		constraint userAuth_passHash_NN not null,
	password_salt text
		constraint userAuth_passSalt_NN not null,
	created timestamp
		default CURRENT_TIMESTAMP,
	last_login timestamp,
	failed_logins int
		default 0,

	--PK
	constraint userAuth_PK primary key (auth_id),
	--FK
	constraint userAuth_userID_FK
		foreign key (user_id) references users(user_id),
	constraint userAuth_email_FK
		foreign key (email) references users(email)
		DEFERRABLE INITIALLY DEFERRED
);

create table healthcare_provider (
	healthcare_ID serial,
	healthcare_name varchar(50)
		constraint healthcare_name_NN not null ,
	healthcare_address varchar(100)
		constraint healthcare_address_NN not null,
	healthcare_phone varchar(20)
		constraint healthcare_phone_NN not null,

	--PK
	constraint healthCare_provider_PK primary key (healthcare_id)


);

create table doctors (
	user_id int,
	healthcare_provider integer
		constraint doctor_healthcare_provider_NN not null,
	role varchar(50),

	--PK
	constraint doctors_PK primary key (user_id),
	--FK
	constraint doctors_user_id_FK
		foreign key (user_id) references users(user_id),

	constraint doctors_healthCare_provider_FK
		foreign key (healthcare_provider) references healthcare_provider(healthcare_ID)

);

create table patient (
	user_id integer,
	patientNotes text,
	healthcare_provider integer, -- should be optional I think

	--PK
	constraint patient_userID_PK primary key (user_id),

	--FK
	constraint patient_user_id_fk
		foreign key (user_id) references users(user_id),
	constraint patient_healthCare_provider_FK
		foreign key (healthcare_provider) references healthcare_provider(healthcare_id)

);




-- Table containin the infomation about an x-ray upload
create table upload (
	upload_id serial,
	upload_name varchar(300)
		constraint upload_name_NN not null,
	upload_notes text,
	upload_owner integer,
	upload_date date
		default CURRENT_DATE
		constraint upload_date_NN not null,

	-- PK
	constraint upload_PK primary key (upload_id),
	--FK
	constraint upload_owner_FK
		foreign key (upload_owner) references users(user_id)

);


create table upload_access (
	upload_id integer,
	user_id integer,

	permissions integer -- 0 no acces, 1 read , 2 write, 3 delete possible perms
		default 1
		constraint upload_permission_valid check (permissions >= 0 and permissions < 4)
		constraint upload_access_perm_NN not null,

	--PK
	constraint upload_access_PK primary key (upload_id , user_id),
	--FK
	constraint upload_access_upload_id_FK
		foreign key (upload_id) references upload(upload_id),
	constraint upload_access_userid_FK
		foreign key (user_id) references users(user_id)
);

create table xray_image (
	xray_id serial,
	upload_id integer,
	notes text, -- doctor might be able to add notes to an upload
	upload_date date
		default CURRENT_DATE
		constraint upload_date_NN not null,
	prediction text, -- result of the model
	bone_name varchar(25),
	fracture boolean -- might be useful for labelling or tagging.
		default false,

	image_data bytea
		constraint xray_image_data_NN not null,

	ai_feedback text,

	-- PK
	constraint xray_image_PK primary key (xray_id , upload_id),

	-- FK
	constraint xray_image_uploadID_FK
		foreign key (upload_id) references upload(upload_id)

);


create table messages (
    message_id serial,
    sender_id integer
        constraint message_sender_id_NN not null,
    receiver_id integer
        constraint message_receiver_id_NN not null,
    content text,
    send_time timestamp default CURRENT_TIMESTAMP,

    -- PK
    constraint message_PK primary key (message_id),

    -- FKs
    constraint message_sender_userid_FK
        foreign key (sender_id) references users(user_id),
    constraint message_receiver_userid_FK
        foreign key (receiver_id) references users(user_id)
);


INSERT INTO lyaan760.healthcare_provider (healthcare_name,healthcare_address,healthcare_phone) VALUES
	 ('University of Otago Student Health','Walsh Street and, Albany Street, Dunedin North, Dunedin 9016','034798212'),
	 ('Dunedin Urgent Doctors & Accident Centre','18 Filleul Street Dunedin Central Dunedin 9016','034792900');